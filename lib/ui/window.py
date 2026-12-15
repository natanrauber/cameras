import sys
from ctypes import byref, c_int, sizeof
from tkinter import Tk

def configWindow(root: Tk) -> None:
    # ctypes.windll only exists on Windows; importing it at module level
    # crashed the app on import on Linux/macOS. The DWM title-bar styling
    # below is Windows-only, so no-op elsewhere.
    if sys.platform != "win32":
        return
    from ctypes import windll

    HWND = windll.user32.GetParent(root.winfo_id())
    windll.dwmapi.DwmSetWindowAttribute(
        HWND,
        34,
        byref(c_int(0x00222222)),
        sizeof(c_int),
    )
    windll.dwmapi.DwmSetWindowAttribute(
        HWND,
        35,
        byref(c_int(0x00222222)),
        sizeof(c_int),
    )
    windll.dwmapi.DwmSetWindowAttribute(
        HWND,
        36,
        byref(c_int(0x00FFFFFF)),
        sizeof(c_int),
    )