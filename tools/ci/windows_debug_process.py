"""Collect image and lifetime events from one owned Win32 debugging tree."""

import ctypes
import os
import subprocess
from dataclasses import dataclass
from hashlib import file_digest
from time import monotonic, time_ns

from tools.ci.linux_git_observer import ObservationUnavailable

DWORD = ctypes.c_uint32
HANDLE = ctypes.c_void_p
ULONG_PTR = ctypes.c_size_t
DEBUG_PROCESS = 1
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
EXCEPTION_BREAKPOINT = 0x80000003
ERROR_SEM_TIMEOUT = 121
_FILETIME_EPOCH = 116444736000000000


@dataclass(frozen=True)
class Image:
    path: str
    sha256: str


@dataclass(frozen=True)
class Spawn:
    pid: int
    parent: int
    micros: int
    image: Image


@dataclass(frozen=True)
class Exit:
    pid: int
    micros: int
    code: int


class _ExceptionRecord(ctypes.Structure):
    _fields_ = [
        ("code", DWORD),
        ("flags", DWORD),
        ("record", HANDLE),
        ("address", HANDLE),
        ("parameters", DWORD),
        ("information", ULONG_PTR * 15),
    ]


class _ExceptionInfo(ctypes.Structure):
    _fields_ = [("record", _ExceptionRecord), ("first_chance", DWORD)]


class _CreateProcessInfo(ctypes.Structure):
    # Only the leading file and process handles are consumed.
    _fields_ = [("file", HANDLE), ("process", HANDLE)]


class _ExitProcessInfo(ctypes.Structure):
    _fields_ = [("code", DWORD)]


class _EventData(ctypes.Union):
    _fields_ = [
        ("exception", _ExceptionInfo),
        ("create_process", _CreateProcessInfo),
        ("exit_process", _ExitProcessInfo),
        ("dll_file", HANDLE),
    ]


class _DebugEvent(ctypes.Structure):
    _fields_ = [
        ("code", DWORD),
        ("pid", DWORD),
        ("tid", DWORD),
        ("data", _EventData),
    ]


class _ProcessInfo(ctypes.Structure):
    _fields_ = [
        ("reserved", HANDLE * 4),
        ("pid", ULONG_PTR),
        ("parent", ULONG_PTR),
    ]


class _FileTime(ctypes.Structure):
    _fields_ = [("low", DWORD), ("high", DWORD)]

    def micros(self):
        raw = (self.high << 32) | self.low
        if raw < _FILETIME_EPOCH:
            raise ObservationUnavailable("missing Windows process timestamp")
        return (raw - _FILETIME_EPOCH) // 10


class DebugTree:
    def __init__(self):
        if os.name != "nt":
            raise ObservationUnavailable("Win32 debugging is unavailable")
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        ntdll = ctypes.WinDLL("ntdll")
        signature = self._signature
        self.wait = signature(
            kernel.WaitForDebugEventEx, ctypes.c_int, ctypes.POINTER(_DebugEvent), DWORD
        )
        self.continue_event = signature(
            kernel.ContinueDebugEvent, ctypes.c_int, DWORD, DWORD, DWORD
        )
        self.kill_on_exit = signature(
            kernel.DebugSetProcessKillOnExit, ctypes.c_int, ctypes.c_int
        )
        self.close = signature(kernel.CloseHandle, ctypes.c_int, HANDLE)
        self.terminate = signature(kernel.TerminateProcess, ctypes.c_int, HANDLE, DWORD)
        self.final_path = signature(
            kernel.GetFinalPathNameByHandleW,
            DWORD,
            HANDLE,
            ctypes.c_wchar_p,
            DWORD,
            DWORD,
        )
        self.query = signature(
            ntdll.NtQueryInformationProcess,
            ctypes.c_int32,
            HANDLE,
            DWORD,
            ctypes.POINTER(_ProcessInfo),
            DWORD,
            ctypes.POINTER(DWORD),
        )
        self.times = signature(
            kernel.GetProcessTimes,
            ctypes.c_int,
            HANDLE,
            *([ctypes.POINTER(_FileTime)] * 4),
        )

    @staticmethod
    def _signature(function, result, *arguments):
        function.restype = result
        function.argtypes = arguments
        return function

    @staticmethod
    def _error(operation):
        return ObservationUnavailable(
            f"Windows debugger could not {operation} ({ctypes.get_last_error()})"
        )

    def _creation_time(self, process):
        created, exited, kernel, user = (_FileTime() for _ in range(4))
        if not self.times(process, *map(ctypes.byref, (created, exited, kernel, user))):
            raise self._error("read owned process timestamps")
        return created.micros()

    def _parent(self, process, pid):
        info = _ProcessInfo()
        length = DWORD()
        status = self.query(
            process, 0, ctypes.byref(info), ctypes.sizeof(info), ctypes.byref(length)
        )
        if status or length.value != ctypes.sizeof(info) or info.pid != pid:
            raise ObservationUnavailable("Windows process parent identity unavailable")
        return info.parent

    def _image(self, handle):
        import msvcrt

        if not handle:
            raise ObservationUnavailable("Windows debug event has no executable handle")
        descriptor = None
        try:
            buffer = ctypes.create_unicode_buffer(32768)
            length = self.final_path(handle, buffer, len(buffer), 0)
            if length <= 4 or length >= len(buffer):
                raise self._error("identify the loaded executable")
            path = buffer.value
            if not path.startswith("\\\\?\\") or path[4:8].casefold() == "unc\\":
                raise ObservationUnavailable("unresolved Windows executable path")
            descriptor = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
            with os.fdopen(descriptor, "rb") as stream:
                stream.seek(0)
                return Image(path[4:], file_digest(stream, "sha256").hexdigest())
        finally:
            if descriptor is None:
                self.close(handle)

    def run(self, argv, *, cwd, environment, timeout):
        process = subprocess.Popen(
            argv, cwd=cwd, env=environment, creationflags=DEBUG_PROCESS
        )
        deadline = monotonic() + timeout
        active = {}
        initial_breaks = set()
        records = []
        try:
            if not self.kill_on_exit(1):
                raise self._error("enforce owned process cleanup")
            for _ in range(20000):
                remaining = int((deadline - monotonic()) * 1000)
                if remaining <= 0:
                    raise ObservationUnavailable("Windows process tree did not drain")
                event = _DebugEvent()
                if not self.wait(
                    ctypes.byref(event), remaining if active or not records else 50
                ):
                    if (
                        ctypes.get_last_error() == ERROR_SEM_TIMEOUT
                        and records
                        and not active
                    ):
                        return process.pid, records
                    raise self._error("drain the owned process tree")
                disposition = DBG_CONTINUE
                if event.code == 3:
                    data = event.data.create_process
                    if event.pid in active or not data.process:
                        self.close(data.file)
                        raise ObservationUnavailable(
                            "ambiguous Windows process lifetime"
                        )
                    active[event.pid] = data.process
                    image = self._image(data.file)
                    records.append(
                        Spawn(
                            event.pid,
                            self._parent(data.process, event.pid),
                            self._creation_time(data.process),
                            image,
                        )
                    )
                elif event.pid not in active:
                    raise ObservationUnavailable("unattributed Windows debugger event")
                elif event.code == 5:
                    records.append(
                        Exit(event.pid, time_ns() // 1000, event.data.exit_process.code)
                    )
                    del active[event.pid]
                elif event.code == 6 and event.data.dll_file:
                    self.close(event.data.dll_file)
                elif event.code == 1:
                    if (
                        event.data.exception.record.code == EXCEPTION_BREAKPOINT
                        and event.data.exception.first_chance
                        and event.pid not in initial_breaks
                    ):
                        initial_breaks.add(event.pid)
                    else:
                        disposition = DBG_EXCEPTION_NOT_HANDLED
                elif event.code not in {2, 4, 6, 7, 8}:
                    raise ObservationUnavailable("unsupported Windows debugger event")
                if not self.continue_event(event.pid, event.tid, disposition):
                    raise self._error("continue an owned debug event")
            raise ObservationUnavailable("Windows debugger event limit exceeded")
        except BaseException:
            for handle in active.values():
                self.terminate(handle, 1)
            if process.poll() is None:
                process.kill()
            raise
