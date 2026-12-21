import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import comtypes
from jarvis import uia
comtypes.CoInitialize()
sc = uia.Scanner()
end = time.time() + 15*60
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "live_dump.txt")
while time.time() < end:
    try:
        s = sc.scan()
        lines = []
        if s:
            lines.append(f"FG={s.foreground} MIN={s.minimized} N={len(s.elems)}")
            for e in s.elems:
                if e.visible():
                    lines.append("  "*e.depth + f"{e.lct} | {e.name!r} | {e.aid!r} | {e.rect}")
        else:
            lines.append("NONE")
        tmp = out + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        os.replace(tmp, out)
    except Exception as ex:
        with open(out + ".err", "a") as f: f.write(repr(ex) + "\n")
    time.sleep(2)
