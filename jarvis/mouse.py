"""Osserva i clic del mouse (senza bloccarli) per capire quando hai fatto il passo.
Usa un hook di sistema a basso livello: vede ogni clic, anche quelli velocissimi e dentro i menu."""
import time, threading, ctypes, queue
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WH_MOUSE_LL = 14
WM_LBUTTONDOWN, WM_LBUTTONUP = 0x0201, 0x0202

class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("pt", wintypes.POINT), ("mouseData", wintypes.DWORD), ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

LRESULT = ctypes.c_ssize_t
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
user32.CallNextHookEx.restype = LRESULT
kernel32.GetModuleHandleW.restype = wintypes.HMODULE


class MouseWatcher:
    def __init__(self):
        self.raw = queue.Queue()
        self.down_pos = None
        self.last_click = (None, 0)
        self.events = []
        self._hook = None
        self._proc = HOOKPROC(self._cb)
        threading.Thread(target=self._run, daemon=True).start()

    def _cb(self, nCode, wParam, lParam):
        if nCode >= 0 and wParam in (WM_LBUTTONDOWN, WM_LBUTTONUP):
            info = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
            self.raw.put((wParam, (info.pt.x, info.pt.y), time.time()))
        return user32.CallNextHookEx(self._hook, nCode, wParam, lParam)

    def _run(self):
        self._hook = user32.SetWindowsHookExW(WH_MOUSE_LL, self._proc, kernel32.GetModuleHandleW(None), 0)
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def poll(self):
        while True:
            try:
                kind, pos, t = self.raw.get_nowait()
            except queue.Empty:
                break
            if kind == WM_LBUTTONDOWN:
                self.down_pos = pos
            elif kind == WM_LBUTTONUP:
                start = self.down_pos or pos
                self.down_pos = None
                moved = abs(pos[0] - start[0]) + abs(pos[1] - start[1])
                if moved > 12:
                    self.events.append(("drag", start, pos))
                else:
                    lp, lt = self.last_click
                    if lp and t - lt < 0.6 and abs(lp[0] - pos[0]) + abs(lp[1] - pos[1]) < 10:
                        self.events.append(("double", pos, pos))
                        self.last_click = (None, 0)
                    else:
                        self.events.append(("click", pos, pos))
                        self.last_click = (pos, t)

    def take(self):
        ev, self.events = self.events, []
        return ev


def inside(pos, rect, margin=6):
    if not rect:
        return False
    x, y = pos
    l, t, r, b = rect
    return l - margin <= x <= r + margin and t - margin <= y <= b + margin
