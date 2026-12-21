import sys, time
import uiautomation as auto
import win32gui, win32process, win32api, win32con
out = open(sys.argv[1], "w", encoding="utf-8")
def exe(pid):
    try:
        h = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        return win32process.GetModuleFileNameEx(h, 0)
    except Exception:
        return ""
found = []
def cb(hwnd, _):
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    if "ableton live" in exe(pid).lower() and win32gui.IsWindowVisible(hwnd):
        found.append((hwnd, win32gui.GetWindowText(hwnd), win32gui.GetClassName(hwnd)))
win32gui.EnumWindows(cb, None)
for f in found: out.write(f"HWND {f}\n")
main = [f for f in found if "Ableton Live" in f[1]]
if not main: out.write("NO ABLETON WINDOW\n"); sys.exit()
hwnd = main[0][0]
win32gui.ShowWindow(hwnd, 3)
time.sleep(2.5)
import comtypes.client
UIA = comtypes.client.GetModule("UIAutomationCore.dll")
ia = comtypes.client.CreateObject(UIA.CUIAutomation, interface=UIA.IUIAutomation)
root = ia.ElementFromHandle(hwnd)
out.write(f"ROOT name={root.CurrentName!r} type={root.CurrentControlType} lct={root.CurrentLocalizedControlType!r}\n")
walker = ia.RawViewWalker
count = 0
def walk(el, d):
    global count
    if d > 40 or count > 10000: return
    try: ch = walker.GetFirstChildElement(el)
    except Exception: ch = None
    while ch:
        count += 1
        try:
            r = ch.CurrentBoundingRectangle
            out.write("  "*d + f"t={ch.CurrentControlType} lct={ch.CurrentLocalizedControlType!r} name={ch.CurrentName!r} aid={ch.CurrentAutomationId!r} help={ch.CurrentHelpText!r} rect=({r.left},{r.top},{r.right},{r.bottom})\n")
        except Exception as e:
            out.write("  "*d + f"ERR {e}\n")
        walk(ch, d+1)
        try: ch = walker.GetNextSiblingElement(ch)
        except Exception: ch = None
t=time.time(); walk(root, 0)
out.write(f"\nTOTAL {count} in {time.time()-t:.1f}s\n")
