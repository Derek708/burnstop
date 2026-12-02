from __future__ import annotations

import platform
import sys
from pathlib import Path


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def set_autostart(enabled: bool) -> None:
    if platform.system() != "Windows":
        return
    import winreg

    executable = Path(sys.executable)
    if getattr(sys, "frozen", False):
        command = f'"{executable}" --background'
    else:
        windowed_python = executable.with_name("pythonw.exe")
        if windowed_python.exists():
            executable = windowed_python
        main_path = Path(__file__).resolve().parents[1] / "main.py"
        command = f'"{executable}" "{main_path}" --background'
    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE
    ) as key:
        if enabled:
            winreg.SetValueEx(key, "Burnstop", 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(key, "Burnstop")
            except FileNotFoundError:
                pass
