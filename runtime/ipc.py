"""One authenticated Windows helper, one inbound pipe and a private pagefile mapping."""
from __future__ import annotations

import ctypes as c
from ctypes import wintypes as w
from contextlib import ExitStack
from dataclasses import dataclass
from enum import IntEnum
import logging
from pathlib import Path
import os
import secrets
import struct
import subprocess
import threading

import ntsecuritycon
import pywintypes
import win32api
import win32con
import win32event
import win32pipe
import win32security
import winerror

MAGIC, VERSION = 0x31434757, 1
MAX_PIXELS = 4096 * 2304
SLOTS = 3
STRIDE = 64 + 4 * MAX_PIXELS
MAP_BYTES = 64 + SLOTS * STRIDE
WIRE = struct.Struct("<IHH16sQQQQQII1024s")
# Match Channel in native/common/channel.hpp. GENERIC_WRITE includes
# FILE_CREATE_PIPE_INSTANCE. The helper only writes and checks the server PID.
PIPE_CLIENT_ACCESS = (
    ntsecuritycon.FILE_WRITE_DATA | ntsecuritycon.FILE_READ_ATTRIBUTES | win32con.SYNCHRONIZE
)
KERNEL = c.WinDLL("kernel32", use_last_error=True)
USER = c.WinDLL("user32", use_last_error=True)
USER.GetForegroundWindow.restype = w.HWND
USER.GetWindowThreadProcessId.argtypes = (w.HWND, c.POINTER(w.DWORD))
USER.GetWindowThreadProcessId.restype = w.DWORD
USER.AllowSetForegroundWindow.argtypes = (w.DWORD,)
USER.AllowSetForegroundWindow.restype = w.BOOL


def _handoff_picker_focus(pid: int) -> None:
    """Offer our own foreground permission to the child, never to other apps."""
    foreground = USER.GetForegroundWindow()
    owner = w.DWORD()
    if not foreground or not USER.GetWindowThreadProcessId(foreground, c.byref(owner)):
        return
    # Windows may decline if focus changes. The owner remains on the taskbar.
    if owner.value == os.getpid() and not USER.AllowSetForegroundWindow(pid):
        logging.getLogger("capture.session").warning(
            "Allow picker foreground activation: %s", c.WinError(c.get_last_error())
        )


def _api(name, result, *args):
    proc = getattr(KERNEL, name)
    proc.restype, proc.argtypes = result, args
    return proc


_H, _D, _P, _B = w.HANDLE, w.DWORD, c.c_void_p, w.BOOL
_create_mapping = _api("CreateFileMappingW", _H, _H, _P, _D, _D, _D, w.LPCWSTR)
_map = _api("MapViewOfFile", _P, _H, _D, _D, _D, c.c_size_t)
_unmap = _api("UnmapViewOfFile", _B, _P)
_event = _api("CreateEventW", _H, _P, _B, _B, w.LPCWSTR)
_mutex = _api("CreateMutexW", _H, _P, _B, w.LPCWSTR)
_release = _api("ReleaseMutex", _B, _H)
_signal = _api("SetEvent", _B, _H)
_close = _api("CloseHandle", _B, _H)
_wait = _api("WaitForSingleObject", _D, _H, _D)
_connect = _api("ConnectNamedPipe", _B, _H, _P)
_pid = _api("GetNamedPipeClientProcessId", _B, _H, c.POINTER(_D))
_read = _api("ReadFile", _B, _H, _P, _D, c.POINTER(_D), _P)


def checked(value):
    if not value:
        raise c.WinError(c.get_last_error())
    return value


def available(handle: int) -> bool:
    result = _wait(handle, 0)
    if result == 258:  # WAIT_TIMEOUT
        return False
    if result == 0x80:
        checked(_release(handle))
        raise RuntimeError("Capture slot abandoned by its owner")
    if result:
        raise c.WinError(c.get_last_error())
    return True


def release_slot(handle: int) -> None:
    checked(_release(handle))


class Phase(IntEnum):
    PICKING = 1
    ACTIVE = 2
    ENDED = 3
    FAULT = 4


@dataclass(frozen=True, slots=True)
class Status:
    phase: Phase
    generation: int
    captured: int
    dropped: int
    published: int
    max_gap_100ns: int
    width: int
    height: int
    detail: str


def restricted_pipe(name: str):
    token = win32security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
    try:
        groups = win32security.GetTokenInformation(token, win32security.TokenGroups)
        logon = next((sid for sid, flags in groups if flags & 0xC0000000 == 0xC0000000), None)
        if logon is None:
            raise PermissionError("No interactive logon SID for capture pipe")
        acl = win32security.ACL()
        acl.AddAccessAllowedAce(win32security.ACL_REVISION, PIPE_CLIENT_ACCESS, logon)
        descriptor = win32security.SECURITY_DESCRIPTOR()
        descriptor.SetSecurityDescriptorDacl(True, acl, False)
        security = pywintypes.SECURITY_ATTRIBUTES()
        security.SECURITY_DESCRIPTOR = descriptor
        security.bInheritHandle = False
        return win32pipe.CreateNamedPipe(
            name, win32pipe.PIPE_ACCESS_INBOUND | win32pipe.FILE_FLAG_FIRST_PIPE_INSTANCE,
            win32pipe.PIPE_TYPE_MESSAGE | win32pipe.PIPE_READMODE_MESSAGE
            | win32pipe.PIPE_NOWAIT | win32pipe.PIPE_REJECT_REMOTE_CLIENTS,
            1, 4096, 65536, 0, security,
        )
    finally:
        token.Close()


class Cancellation:
    """Revocation reaches the native event even when the worker is busy."""
    def __init__(self) -> None:
        self.requested = threading.Event()
        self._lock = threading.Lock()
        self._handle = None

    def bind(self, handle: int | None) -> None:
        with self._lock:
            self._handle = handle
            if handle and self.requested.is_set():
                checked(_signal(handle))

    def revoke(self) -> None:
        self.requested.set()
        with self._lock:
            if self._handle:
                checked(_signal(self._handle))


class LocalChannel:
    def __init__(self, cancel: Cancellation) -> None:
        self.cancel = cancel
        self.cookie = secrets.token_bytes(16)
        self._stack = ExitStack()
        self._connected = False
        self._last: Status | None = None
        self.process: subprocess.Popen | None = None

    def _own(self, handle: int) -> int:
        checked(handle)
        self._stack.callback(lambda: checked(_close(handle)))
        return handle

    def launch(self, helper: Path) -> None:
        if not helper.is_file():
            raise FileNotFoundError(f"Build the native capture helper first. Missing {helper}")
        suffix, handles = self._prepare()
        if not self.cancel.requested.is_set():
            self._spawn(helper, suffix, handles)

    def _prepare(self) -> tuple[str, list[int]]:
        suffix = secrets.token_hex(16)
        self.pipe = restricted_pipe(r"\\.\pipe\WindowsAgent-" + suffix)
        self._stack.callback(self.pipe.Close)
        mapping = self._own(_create_mapping(-1, None, 4, 0, MAP_BYTES, None))
        self.address = checked(_map(mapping, 6, 0, 0, MAP_BYTES))
        self._stack.callback(lambda: checked(_unmap(self.address)))
        header = struct.pack("<II16s", MAGIC, VERSION, self.cookie)
        c.memmove(self.address, header, len(header))
        stop = self.stop_event = self._own(_event(None, True, False, None))
        self.cancel.bind(stop)
        self._stack.callback(self.cancel.bind, None)
        self.ready = self._own(_event(None, False, False, None))
        self.locks = tuple(self._own(_mutex(None, False, None)) for _ in range(SLOTS))
        return suffix, [mapping, stop, self.ready, *self.locks]

    def wait_for_frame(self, timeout_ms: int) -> bool:
        """Worker only. Stop wins simultaneous signals. Ready is auto-reset."""
        result = win32event.WaitForMultipleObjects(
            (self.stop_event, self.ready), False, timeout_ms
        )
        return result == win32event.WAIT_OBJECT_0 + 1

    def _spawn(self, helper: Path, suffix: str, handles: list[int]) -> None:
        startup = subprocess.STARTUPINFO()
        startup.lpAttributeList = {"handle_list": handles}
        # Only the session worker launches a child. These handles have no public names.
        with ExitStack() as inheritance:
            for handle in handles:
                os.set_handle_inheritable(handle, True)
                inheritance.callback(os.set_handle_inheritable, handle, False)
            environment = {k: v for k, v in os.environ.items() if k.upper() in {
                "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA",
                "APPDATA", "PROGRAMDATA", "PROGRAMFILES", "COMMONPROGRAMFILES",
            }}
            self.process = subprocess.Popen(
                [str(helper), suffix, str(os.getpid()), *map(str, handles)],
                startupinfo=startup, close_fds=True, cwd=helper.parent,
                env=environment, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if not self.cancel.requested.is_set():
                _handoff_picker_focus(self.process.pid)

    def connect(self) -> bool:
        if self._connected:
            return True
        # PIPE_NOWAIT can report success when the instance starts listening.
        # Only ERROR_PIPE_CONNECTED identifies a current connection.
        if _connect(int(self.pipe), None):
            return False
        error = c.get_last_error()
        if error == winerror.ERROR_PIPE_LISTENING:
            return False
        # A fast Stop can leave complete records queued after the client
        # closed. Never drain them unless Windows still attests its PID.
        if error not in (winerror.ERROR_PIPE_CONNECTED, winerror.ERROR_NO_DATA):
            raise c.WinError(error)
        peer = _D()
        checked(_pid(int(self.pipe), c.byref(peer)))
        if not self.process or self.process.pid != peer.value:
            raise PermissionError("Unexpected capture pipe peer")
        self._connected = True
        return True

    def _validate(self, data: bytes) -> Status:
        magic, version, phase, cookie, *values, detail = WIRE.unpack(data)
        if (magic, version) != (MAGIC, VERSION) or not secrets.compare_digest(cookie, self.cookie):
            raise PermissionError("Incompatible version or capture session")
        if b"\0" not in detail:
            raise ValueError("Unterminated capture status detail")
        status = Status(Phase(phase), *values, detail.split(b"\0", 1)[0].decode("utf-8", "replace"))
        if status.width * status.height > MAX_PIXELS or max(status.width, status.height) > 8192:
            raise ValueError("Capture dimensions out of bounds")
        if status.phase == Phase.ACTIVE and not (status.generation and status.width and status.height):
            raise ValueError("Invalid active source")
        if status.published + status.dropped > status.captured:
            raise ValueError("Invalid frame counters")
        if self._last and any(getattr(status, k) < getattr(self._last, k)
                              for k in ("phase", "captured", "generation", "dropped", "published")):
            raise ValueError("Regressing capture state")
        self._last = status
        return status

    def receive(self) -> Status | None:
        if not self.connect():
            return None
        # One native WriteFile is one record. Never join short writes or
        # accept a valid-looking prefix of a larger message.
        packet = c.create_string_buffer(WIRE.size)
        count = _D()
        if not _read(int(self.pipe), packet, WIRE.size, c.byref(count), None):
            error = c.get_last_error()
            if error == winerror.ERROR_NO_DATA:  # Empty PIPE_NOWAIT queue
                return None
            if error == winerror.ERROR_MORE_DATA:
                raise ValueError("Oversized capture status")
            raise c.WinError(error)
        if count.value != WIRE.size:
            raise ValueError("Incomplete capture status")
        return self._validate(packet.raw)

    @property
    def generation(self) -> int:
        # Aligned 64-bit load on Windows x64. Slot data itself is protected by mutexes.
        return c.c_uint64.from_address(self.address + 24).value

    def close(self) -> None:
        self._stack.close()
