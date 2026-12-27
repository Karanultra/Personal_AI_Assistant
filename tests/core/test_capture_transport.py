"""Windows pipe checks with real processes, no picker, screen or media."""
from __future__ import annotations

import asyncio
import ctypes
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest

if sys.platform == "win32":
    import _winapi

    import psutil
    import pywintypes
    import win32api
    import win32con
    import win32event
    import win32pipe
    import win32security as security
    import winerror

    from perception.frames import FrameReader
    from runtime.ipc import (
        MAGIC, PIPE_CLIENT_ACCESS, VERSION, WIRE, Cancellation, LocalChannel, Phase, available,
    )
    from runtime.lifecycle import Lifecycle
    from runtime.session import SessionController
    from runtime.settings import Settings


HELPER = Path(__file__).resolve().parents[2] / "build/capture/capture_host.exe"
# The probe inherits no capture handles. Each input line supplies a separate
# write. Keeping stdin open also lets us check silence on a connected pipe.
WRITER = """
import _winapi, sys
pipe = _winapi.CreateFile(sys.argv[1], int(sys.argv[2]), 0, 0, _winapi.OPEN_EXISTING, 0, 0)
try:
    for line in sys.stdin:
        _winapi.WriteFile(pipe, bytes.fromhex(line))
finally:
    _winapi.CloseHandle(pipe)
"""


@unittest.skipUnless(sys.platform == "win32", "Windows named pipes")
class CaptureTransportTests(unittest.TestCase):
    def setUp(self):
        self.channel = LocalChannel(Cancellation())
        self.addCleanup(self.channel.close)
        self.suffix, self.handles = self.channel._prepare()
        self.name = r"\\.\pipe\WindowsAgent-" + self.suffix

    def start_child(self, code=WRITER):
        child = subprocess.Popen(
            [sys._base_executable, "-I", "-S", "-B", "-c", code, self.name, str(PIPE_CLIENT_ACCESS)],
            stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        self.channel.process = child
        self.addCleanup(child.wait, timeout=3)
        self.addCleanup(lambda: child.kill() if child.poll() is None else None)
        self.addCleanup(child.stdin.close)
        return child

    def expect_open_error(self, error, access):
        with self.assertRaises(OSError) as failure:
            handle = _winapi.CreateFile(self.name, access, 0, 0, _winapi.OPEN_EXISTING, 0, 0)
            _winapi.CloseHandle(handle)
        self.assertEqual(failure.exception.winerror, error)

    def wait_until(self, operation):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            result = operation()
            if result:
                return result
            if self.channel.process.poll() is not None:
                self.fail(f"Client exited early with {self.channel.process.returncode}")
            time.sleep(0.01)
        self.fail("Timed out waiting for Windows pipe")

    def test_owner_and_logon_only_write_access(self):
        self.assertFalse(os.get_handle_inheritable(int(self.channel.pipe)))
        self.assertTrue(all(not os.get_handle_inheritable(handle) for handle in self.handles))
        sd = security.GetSecurityInfo(
            self.channel.pipe, security.SE_KERNEL_OBJECT,
            security.OWNER_SECURITY_INFORMATION | security.DACL_SECURITY_INFORMATION,
        )
        token = security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
        self.addCleanup(token.Close)
        self.assertEqual(sd.GetSecurityDescriptorOwner(),
                         security.GetTokenInformation(token, security.TokenOwner))
        groups = security.GetTokenInformation(token, security.TokenGroups)
        logons = [sid for sid, flags in groups if flags & 0xC0000000 == 0xC0000000]
        acl = sd.GetSecurityDescriptorDacl()
        self.assertEqual(acl.GetAceCount(), 1)
        (kind, flags), rights, sid = acl.GetAce(0)
        self.assertEqual((kind, flags), (security.ACCESS_ALLOWED_ACE_TYPE, 0))
        self.assertEqual(logons, [sid])
        self.assertEqual(rights, 0x0002 | 0x0080 | win32con.SYNCHRONIZE)
        self.expect_open_error(winerror.ERROR_ACCESS_DENIED, win32con.GENERIC_READ)
        with self.assertRaises(pywintypes.error) as denied:
            server = win32pipe.CreateNamedPipe(
                self.name, win32pipe.PIPE_ACCESS_INBOUND,
                win32pipe.PIPE_TYPE_MESSAGE | win32pipe.PIPE_READMODE_MESSAGE
                | win32pipe.PIPE_NOWAIT | win32pipe.PIPE_REJECT_REMOTE_CLIENTS,
                1, 4096, 65536, 0, None,
            )
            server.Close()
        self.assertEqual(denied.exception.winerror, winerror.ERROR_ACCESS_DENIED)

    def test_unconnected_pipe_has_no_status(self):
        self.assertIsNone(self.channel.receive())
        self.assertFalse(self.channel._connected)

    def test_frame_wait_preserves_one_notification_and_prioritizes_stop(self):
        reader = FrameReader(self.channel, Settings().maximum_age_ms)
        self.assertFalse(self.channel.wait_for_frame(0))
        win32event.SetEvent(self.channel.ready)
        reader.wait_for_work(100)
        self.assertFalse(available(self.channel.ready))
        reader.wait_for_work(0)
        self.assertTrue(reader._notified)
        self.assertIsNone(reader.latest())  # Mapping has no active generation.
        self.assertFalse(reader._notified)
        win32event.SetEvent(self.channel.ready)
        self.channel.cancel.revoke()
        self.assertFalse(self.channel.wait_for_frame(100))
        self.assertTrue(available(self.channel.ready))

    def connected_session(self):
        child = self.start_child()
        child.stdin.write(self.picking_record().hex().encode("ascii") + b"\n")
        child.stdin.flush()
        self.wait_until(self.channel.connect)
        controller = SessionController(Settings())
        controller.cancel = self.channel.cancel
        return controller, child

    def test_silent_connected_writer_hits_heartbeat_deadline(self):
        controller, child = self.connected_session()
        start = time.perf_counter()
        with self.assertRaisesRegex(TimeoutError, r"heartbeat missing .*phase PICKING, worker poll gap"):
            asyncio.run(controller._observe(self.channel))
        self.assertGreaterEqual(time.perf_counter() - start, controller.settings.heartbeat_seconds)
        self.assertEqual(controller.heartbeat_count, 1)
        self.assertIsNone(child.poll())
        child.stdin.close()
        self.assertEqual(child.wait(timeout=3), 0)

    def test_status_queued_during_worker_pause_is_checked_before_timeout(self):
        controller, child = self.connected_session()
        end = WIRE.pack(MAGIC, VERSION, Phase.ENDED, self.channel.cookie,
                        0, 0, 0, 0, 0, 0, 0, b"Selection cancelled")
        previous = sys.getprofile()

        def pause_after_empty_read(frame, event, result):
            if (event == "return" and frame.f_code is LocalChannel.receive.__code__
                    and result is None and self.channel._last is not None):
                # Pause this consumer after a real PIPE_NOWAIT miss. The peer
                # stays connected and writes the final record during the pause.
                sys.setprofile(previous)
                child.stdin.write(end.hex().encode("ascii") + b"\n")
                child.stdin.flush()
                time.sleep(controller.settings.heartbeat_seconds + 0.05)

        sys.setprofile(pause_after_empty_read)
        try:
            asyncio.run(controller._observe(self.channel))
        finally:
            sys.setprofile(previous)
        self.assertEqual(controller.outcome, "Selection cancelled")
        self.assertEqual(controller.heartbeat_count, 2)
        self.assertGreaterEqual(controller.max_heartbeat_gap_ns, 1_000_000_000)
        child.stdin.close()
        self.assertEqual(child.wait(timeout=3), 0)

    def check_wrong_writer(self, *, close_before_connect):
        self.start_child("import sys; sys.stdin.read()")
        other = _winapi.CreateFile(self.name, PIPE_CLIENT_ACCESS, 0, 0, _winapi.OPEN_EXISTING, 0, 0)
        try:
            # A well-formed packet must never substitute for the OS peer check.
            _winapi.WriteFile(other, self.picking_record())
            if close_before_connect:
                _winapi.CloseHandle(other)
                other = None
            with self.assertRaisesRegex(PermissionError, "Unexpected capture pipe peer"):
                self.channel.receive()
            self.assertFalse(self.channel._connected)
            self.assertIsNone(self.channel._last)
        finally:
            if other is not None:
                _winapi.CloseHandle(other)

    def test_wrong_first_writer_rejected_before_read(self):
        self.check_wrong_writer(close_before_connect=False)

    def test_wrong_closed_writer_rejected_before_read(self):
        self.check_wrong_writer(close_before_connect=True)

    def test_second_writer_blocked_and_pipe_removed_after_stop(self):
        child = self.start_child()
        self.wait_until(self.channel.connect)
        self.assertIsNone(self.channel.receive())
        self.expect_open_error(winerror.ERROR_PIPE_BUSY, PIPE_CLIENT_ACCESS)
        for process in (psutil.Process(), psutil.Process(child.pid)):
            self.assertFalse(any(c.status == psutil.CONN_LISTEN
                                 for c in process.net_connections(kind="tcp")))
        child.stdin.close()
        asyncio.run(Lifecycle.close(self.channel))
        self.assertEqual(child.returncode, 0)
        self.expect_open_error(winerror.ERROR_FILE_NOT_FOUND, PIPE_CLIENT_ACCESS)

    def picking_record(self, *, version=None, cookie=None, detail=b""):
        return WIRE.pack(MAGIC, VERSION if version is None else version, Phase.PICKING,
                         self.channel.cookie if cookie is None else cookie,
                         0, 0, 0, 0, 0, 0, 0, detail)

    def test_rejects_split_record(self):
        record = self.picking_record()
        self.check_invalid_write([record[:1], record[1:]], ValueError, "Incomplete")

    def test_rejects_oversized_record(self):
        self.check_invalid_write([self.picking_record() + b"x"], ValueError, "Oversized")

    def test_rejects_incompatible_version(self):
        data = self.picking_record(version=VERSION + 1)
        self.check_invalid_write([data], PermissionError, "Incompatible")

    def test_rejects_other_session(self):
        other = LocalChannel(Cancellation())
        data = self.picking_record(cookie=other.cookie)
        self.check_invalid_write([data], PermissionError, "Incompatible")

    def test_rejects_unterminated_detail(self):
        data = self.picking_record(detail=b"x" * 1024)
        self.check_invalid_write([data], ValueError, "Unterminated")

    def write_batch(self, records):
        child = self.start_child()
        child.communicate(b"\n".join(record.hex().encode("ascii") for record in records), timeout=5)
        self.assertEqual(child.returncode, 0)

    def test_closed_writer_retains_distinct_status_messages(self):
        # Exercise a client which has already exited at first connect.
        self.write_batch([self.picking_record(), self.picking_record(version=VERSION + 1)])
        self.assertEqual(self.channel.receive().phase, Phase.PICKING)
        with self.assertRaisesRegex(PermissionError, "Incompatible"):
            self.channel.receive()

    def check_invalid_write(self, records, exception, reason):
        self.write_batch(records)
        with self.assertRaisesRegex(exception, reason):
            self.channel.receive()
        self.assertIsNone(self.channel._last)

    def run_stopped_helper(self):
        # Reproduce Stop racing spawn. The helper must exit before initializing
        # WinRT. It still validates the server PID, mapping and status channel.
        self.channel.cancel.revoke()
        self.assertTrue(available(self.handles[1]))
        self.channel._spawn(HELPER, self.suffix, self.handles)
        child = self.channel.process
        self.addCleanup(child.wait, timeout=3)
        self.addCleanup(lambda: child.kill() if child.poll() is None else None)
        self.assertTrue(all(not os.get_handle_inheritable(handle) for handle in self.handles))
        return child.wait(timeout=5)

    @unittest.skipUnless(HELPER.is_file(), "Build the Windows capture helper first")
    def test_native_rejects_incompatible_mapping(self):
        # The protocol is the second uint32_t in the real shared Header.
        ctypes.c_uint32.from_address(self.channel.address + 4).value = VERSION + 1
        result = self.run_stopped_helper()
        self.assertEqual(result, 0x80070000 | winerror.ERROR_REVISION_MISMATCH)

    @unittest.skipUnless(HELPER.is_file(), "Build the Windows capture helper first")
    def test_native_handshake_with_stop_already_signaled(self):
        self.assertEqual(self.run_stopped_helper(), 0)
        # Cancellation preceded WinRT setup. The validated terminal packet
        # must arrive first, without claiming a ready picker.
        end = self.channel.receive()
        self.assertEqual((end.phase, end.detail), (Phase.ENDED, "Stopped before selection"))
        asyncio.run(Lifecycle.close(self.channel))
        self.expect_open_error(winerror.ERROR_FILE_NOT_FOUND, PIPE_CLIENT_ACCESS)
