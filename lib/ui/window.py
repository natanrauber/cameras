from ctypes import byref, c_int, sizeof, windll
from tkinter import Tk

def configWindow(root: Tk) -> None:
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