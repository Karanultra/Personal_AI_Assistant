"""Non-GUI shutdown checks using Windows events and short-lived owned processes."""
import asyncio
import subprocess
import sys
import unittest

if sys.platform == "win32":
    import win32api
    import win32con
    import win32event

    from runtime.ipc import Cancellation, LocalChannel
    from runtime.lifecycle import Lifecycle
    from runtime.session import SessionController
    from runtime.settings import Settings


@unittest.skipUnless(sys.platform == "win32", "Windows process and event contracts")
class SessionCleanupTests(unittest.TestCase):
    def channel_with_child(self, code: str) -> LocalChannel:
        channel = LocalChannel(Cancellation())
        # Use the interpreter directly so the process under test owns no launcher child.
        child = subprocess.Popen(
            [sys._base_executable, "-I", "-S", "-B", "-c", code],
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        channel.process = child
        self.addCleanup(child.wait, timeout=3)
        self.addCleanup(lambda: child.kill() if child.poll() is None else None)
        return channel

    def test_shutdown_signals_event_and_collects_exit(self):
        event = win32event.CreateEvent(None, True, False, None)
        self.addCleanup(event.Close)
        channel = self.channel_with_child("pass")
        channel.cancel.bind(int(event))
        asyncio.run(Lifecycle.close(channel))
        self.assertEqual(win32event.WaitForSingleObject(event, 0), win32event.WAIT_OBJECT_0)
        self.assertEqual(channel.process.returncode, 0)

    def test_failed_signal_still_collects_exit_and_reports_windows_error(self):
        event = win32event.CreateEvent(None, True, False, None)
        self.addCleanup(event.Close)
        process = win32api.GetCurrentProcess()
        read_only = win32api.DuplicateHandle(
            process, event, process, win32con.SYNCHRONIZE, False, 0
        )
        self.addCleanup(read_only.Close)
        channel = self.channel_with_child("pass")
        channel.cancel.bind(int(read_only))
        with self.assertRaises(OSError) as failure:
            asyncio.run(Lifecycle.close(channel))
        self.assertEqual(failure.exception.winerror, 5)  # ERROR_ACCESS_DENIED
        self.assertTrue(channel.cancel.requested.is_set())
        self.assertEqual(channel.process.returncode, 0)

    def test_unresponsive_child_exit_is_confirmed_and_reported(self):
        channel = self.channel_with_child("import time; time.sleep(4)")
        with self.assertRaisesRegex(TimeoutError, "was terminated"):
            asyncio.run(Lifecycle.close(channel))
        self.assertIsNotNone(channel.process.returncode)
        self.assertNotEqual(channel.process.returncode, 0)

    def test_prelaunch_stop_preserves_only_the_old_workers_terminal_result(self):
        old = SessionController.create(Settings())
        old.stop()
        old.start()
        old._thread.join(timeout=5)
        self.assertTrue(old.cleanup_confirmed)
        fresh = SessionController.create(Settings())
        self.assertIsNone(fresh.take())
        self.assertFalse(fresh.cancel.requested.is_set())
        old.stop()
        final = old.take()
        self.assertIsNotNone(final)
        self.assertFalse(final.error, final.terminal)
        self.assertEqual(final.terminal, "Stopped")
        self.assertIsNone(old.take())
