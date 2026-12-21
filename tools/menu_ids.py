import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import win32gui, ctypes
from jarvis import uia
out = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "menu_ids.txt"), "w", encoding="utf-8")
h = uia.main_window()
m = win32gui.GetMenu(h)
u = ctypes.windll.user32
def text(menu, i):
    buf = ctypes.create_unicode_buffer(256)
    u.GetMenuStringW(menu, i, buf, 256, 0x400)
    return buf.value
for i in range(u.GetMenuItemCount(m)):
    sub = u.GetSubMenu(m, i)
    out.write(f"MENU {i} {text(m, i)!r}\n")
    for j in range(u.GetMenuItemCount(sub)):
        out.write(f"   {j} id={u.GetMenuItemID(sub, j)} {text(sub, j)!r}\n")
out.close()
