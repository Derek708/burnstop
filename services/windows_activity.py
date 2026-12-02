from __future__ import annotations

import ctypes
import logging
import platform
from ctypes import wintypes

import psutil


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def idle_seconds() -> float:
    if platform.system() != "Windows":
        return 0.0
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0
    tick = ctypes.windll.kernel32.GetTickCount64()
    return max(0.0, (tick - info.dwTime) / 1000.0)


def active_process_name() -> str:
    """Returns only the executable name; it never reads or stores window titles."""
    if platform.system() != "Windows":
        return "unknown.exe"
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return "unknown.exe"
        pid = wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return psutil.Process(pid.value).name().lower()
    except (psutil.Error, OSError, ValueError):
        logging.getLogger(__name__).debug("No se pudo leer el proceso activo", exc_info=True)
        return "unknown.exe"
