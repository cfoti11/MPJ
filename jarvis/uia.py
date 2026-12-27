"""Lettura dell'interfaccia di Ableton tramite UI Automation di Windows."""
import re, time, threading
import win32gui, win32process, win32api, win32con
import comtypes, comtypes.client

_UIA = None
def _uia():
    global _UIA
    if _UIA is None:
        mod = comtypes.client.GetModule("UIAutomationCore.dll")
        _UIA = (mod, comtypes.client.CreateObject(mod.CUIAutomation, interface=mod.IUIAutomation))
    return _UIA

def _exe(pid):
    try:
        h = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        try:
            return win32process.GetModuleFileNameEx(h, 0)
        finally:
            win32api.CloseHandle(h)
    except Exception:
        return ""

_pid_cache = {}
def ableton_windows():
    """Tutte le finestre visibili del processo Ableton Live (principale + menu/popup)."""
    res = []
    def cb(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        if pid not in _pid_cache:
            _pid_cache[pid] = "ableton live" in _exe(pid).lower()
        if _pid_cache[pid]:
            res.append(hwnd)
    win32gui.EnumWindows(cb, None)
    return res

def main_window():
    for h in ableton_windows():
        if "Ableton Live" in win32gui.GetWindowText(h):
            return h
    return None


class Elem:
    __slots__ = ("aid", "name", "lct", "ctype", "rect", "depth", "parent", "hwnd", "on")
    def __init__(self, aid, name, lct, ctype, rect, depth, parent, hwnd, on=None):
        self.aid, self.name, self.lct, self.ctype = aid or "", name or "", lct or "", ctype
        self.rect, self.depth, self.parent, self.hwnd = rect, depth, parent, hwnd
        self.on = on      # stato acceso/spento delle caselle (es. matita), None se non si sa
    def center(self):
        l, t, r, b = self.rect
        return ((l + r) // 2, (t + b) // 2)
    def visible(self):
        l, t, r, b = self.rect
        return r - l > 2 and b - t > 2
    def path(self):
        p, e = [], self
        while e is not None:
            p.append(e.name or e.aid)
            e = e.parent
        return " > ".join(reversed(p))
    def __repr__(self):
        return f"<{self.lct} {self.name!r} {self.aid!r} {self.rect}>"


class Snapshot:
    def __init__(self, elems, main_rect, minimized, foreground):
        self.elems = elems
        self.main_rect = main_rect
        self.minimized = minimized
        self.foreground = foreground
        self.time = time.time()

    def find_all(self, spec, vars=None):
        return [e for e in self.elems if match(e, spec, vars)]

    def _menubar(self, n):
        """n-esima voce della barra dei menu di Ableton (File=0, Modifica=1, Crea=2…), in qualsiasi lingua."""
        bars = [e for e in self.elems if e.ctype == 50010 and e.visible()]
        if not bars:
            return None
        bar = max(bars, key=lambda e: e.rect[2] - e.rect[0])
        items = [e for e in self.elems if e.parent is bar and e.ctype == 50011 and e.visible()]
        return items[n] if 0 <= n < len(items) else None

    def _menu_item(self, n):
        """n-esima voce (senza separatori) del menu a tendina aperto, in qualsiasi lingua (es. File: Salva come = 9)."""
        bars = [e for e in self.elems if e.ctype == 50010 and e.visible()]
        bar = max(bars, key=lambda e: e.rect[2] - e.rect[0]) if bars else None
        menus = [e for e in self.elems if e.ctype == 50009 and e.visible() and e is not bar]
        if not menus:
            return None
        menu = max(menus, key=lambda e: e.depth)
        items = [e for e in self.elems if e.parent is menu and e.ctype == 50011 and e.visible() and (e.name or "").strip()]
        return items[n] if 0 <= n < len(items) else None

    def _sidebar(self, n):
        """Barra laterale del Browser: "albero" = tutta la barra, n = n-esima voce della Libreria (Tutto=0, Suoni=1, Drums=2…)."""
        trees = [e for e in self.elems if e.ctype == 50023 and e.visible()
                 and any((p.aid or "") == "ContentBrowser" for p in self._ancestors(e))]
        if not trees:
            return None
        tree = min(trees, key=lambda e: e.rect[0])
        if n == "albero":
            return tree
        tops = [e for e in self.elems if e.parent is tree]
        lib = tops[1] if len(tops) > 1 else None          # Raccolte, Libreria, Posizioni
        if lib is None:
            return None
        rows = [e for e in self.elems if e.parent is lib]
        if not (0 <= n < len(rows)):
            return None
        kids = [e for e in self.elems if e.parent is rows[n] and e.visible()]
        return kids[0] if kids else rows[n]

    @staticmethod
    def _ancestors(e):
        p = e.parent
        while p is not None:
            yield p
            p = p.parent

    def find(self, spec, vars=None):
        if spec and "menubar" in spec:
            return self._menubar(int(spec["menubar"]))
        if spec and "menu_pos" in spec:
            # la posizione nel menu aperto è affidabile in ogni lingua; gli id dei comandi cambiano tra un avvio e l'altro
            e = self._menu_item(int(spec["menu_pos"]))
            if e is not None:
                return e
            rest = {k: v for k, v in spec.items() if k != "menu_pos"}
            return self.find(rest, vars) if rest else None
        if spec and "sidebar" in spec:
            e = self._sidebar(spec["sidebar"])
            return e if e is not None and e.visible() else None
        if spec and "dentro" in spec:
            # bersaglio relativo a un elemento (per interfacce non accessibili, es. Magenta Studio)
            par = self.find(spec["dentro"], vars)
            if par is None:
                return None
            bw, bh = spec.get("base", [par.rect[2] - par.rect[0], par.rect[3] - par.rect[1]])
            x0, y0, x1, y1 = spec["box"]
            l, t, r, b = par.rect
            W, H = r - l, b - t
            rect = (int(l + x0 / bw * W), int(t + y0 / bh * H), int(l + x1 / bw * W), int(t + y1 / bh * H))
            return Elem("", spec.get("etichetta", ""), "zona", 0, rect, par.depth + 1, par, par.hwnd)
        hits = [e for e in self.find_all(spec, vars) if e.visible()]
        if not hits:
            return None
        pick = spec.get("pick", "first")
        if pick == "last":
            return hits[-1]
        if isinstance(pick, int):
            return hits[pick] if -len(hits) <= pick < len(hits) else None
        return hits[0]

    def count(self, spec, vars=None):
        return len([e for e in self.find_all(spec, vars) if e.visible()])

    def summary(self, limit=450):
        """Elenco compatto degli elementi utili per l'AI, ognuno con un numero (id).
        Prima i dispositivi e l'editor in basso (dove di solito si lavora), poi trasporto, menu, tracce, browser."""
        def area(e):
            p = e
            while p is not None:
                a = p.aid or ""
                if a.startswith(("TrackView", "ClipDetailView")): return 0
                if a.startswith("Transport"): return 1
                if p.lct in ("Menu", "pannello"): return 1
                if a.startswith(("SessionView", "ArrangementView")): return 2
                if a.startswith("ContentBrowser"): return 3
                p = p.parent
            return 4
        def device(e):
            p = e.parent
            while p is not None:
                if p.lct == "Gruppo di dispositivi":
                    pos = re.findall(r"Device\[(\d+)\]", p.aid or "")
                    return p.name + (f" (n.{int(pos[-1]) + 1} da sinistra)" if pos else "")
                p = p.parent
            return ""
        cand, seen = [], set()
        for e in self.elems:
            if not e.visible() or not (e.name or e.aid):
                continue
            if e.lct in ("testo",) and not e.aid:
                continue
            if e.lct == "Slot" and "Clip" not in e.name and "scena 1" not in e.name:
                continue   # gli slot vuoti sono tanti: tiene solo la prima riga
            cand.append(e)
        cand.sort(key=area)
        out = []
        self.idmap = {}
        for e in cand:
            k = (e.aid, e.name, e.rect)
            if k in seen:
                continue
            seen.add(k)
            i = len(out)
            self.idmap[i] = e
            item = {"id": i, "name": e.name, "tipo": e.lct}
            if e.aid: item["aid"] = e.aid
            d = device(e)
            if d: item["disp"] = d
            out.append(item)
            if len(out) >= limit:
                break
        return out

    def spec_for(self, e):
        """Crea una regola per ritrovare sempre lo stesso elemento negli aggiornamenti successivi."""
        if e.aid and len([x for x in self.elems if x.aid == e.aid and x.visible()]) == 1:
            return {"aid": e.aid}
        spec = {"name": e.name, "lct": e.lct}
        p = e.parent
        while p is not None and not p.aid:
            p = p.parent
        if p is not None and p.aid:
            spec["in_aid"] = re.escape(p.aid)
        if e.aid:
            spec["aid"] = e.aid
        hits = [x for x in self.find_all(spec) if x.visible()]
        for i, x in enumerate(hits):
            if x is e:
                spec["pick"] = i
                break
        return spec


def _fmt(s, vars):
    if vars and isinstance(s, str) and "{" in s:
        try:
            return s.format(**vars)
        except Exception:
            return s
    return s

def match(e, spec, vars=None):
    if not spec:
        return False
    for k, v in spec.items():
        v = _fmt(v, vars)
        if k == "aid" and e.aid != v: return False
        if k == "aid_re" and not re.fullmatch(v, e.aid): return False
        if k == "aid_contains" and v.lower() not in e.aid.lower(): return False
        if k == "name" and e.name.lower() != str(v).lower(): return False
        if k == "name_re" and not re.search(v, e.name, re.I): return False
        if k == "name_contains" and str(v).lower() not in e.name.lower(): return False
        if k == "lct" and e.lct.lower() != str(v).lower(): return False
        if k == "ct" and e.ctype != int(v): return False
        if k == "name_any" and e.name.lower() not in [str(x).lower() for x in v]: return False
        if k == "in_aid":  # un antenato ha questo aid (regex)
            p, ok = e.parent, False
            while p is not None:
                if re.fullmatch(v, p.aid or ""):
                    ok = True; break
                p = p.parent
            if not ok: return False
        if k == "in_name":
            p, ok = e.parent, False
            while p is not None:
                if str(v).lower() in (p.name or "").lower():
                    ok = True; break
                p = p.parent
            if not ok: return False
    return True


class Scanner:
    """Legge l'albero di Ableton in un thread separato, più volte al secondo."""
    def __init__(self, interval=0.35):
        self.interval = interval
        self.snapshot = None
        self._stop = False
        self._lock = threading.Lock()
        self._t = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._t.start()

    def stop(self):
        self._stop = True

    def get(self):
        with self._lock:
            return self.snapshot

    def _run(self):
        comtypes.CoInitialize()
        while not self._stop:
            try:
                snap = self.scan()
            except Exception:
                snap = None
            with self._lock:
                self.snapshot = snap
            time.sleep(self.interval)

    def scan(self):
        mod, ia = _uia()
        wins = ableton_windows()
        main = None
        for h in wins:
            if "Ableton Live" in win32gui.GetWindowText(h):
                main = h
        if main is None:
            return None
        minimized = bool(win32gui.IsIconic(main))
        fg = win32gui.GetForegroundWindow()
        foreground = fg in wins
        walker = ia.RawViewWalker
        elems = []
        def walk(el, depth, parent, hwnd):
            if depth > 40 or len(elems) > 12000:
                return
            try:
                ch = walker.GetFirstChildElement(el)
            except Exception:
                ch = None
            while ch:
                try:
                    r = ch.CurrentBoundingRectangle
                    ct = ch.CurrentControlType
                    e = Elem(ch.CurrentAutomationId, ch.CurrentName, ch.CurrentLocalizedControlType,
                             ct, (r.left, r.top, r.right, r.bottom), depth, parent, hwnd, _toggle(ch) if ct == 50002 else None)
                    elems.append(e)
                    walk(ch, depth + 1, e, hwnd)
                except Exception:
                    pass
                try:
                    ch = walker.GetNextSiblingElement(ch)
                except Exception:
                    ch = None
        # prima i popup/menu (stanno sopra), poi la finestra principale
        for h in [w for w in wins if w != main] + [main]:
            try:
                root = ia.ElementFromHandle(h)
                r = root.CurrentBoundingRectangle
                re_ = Elem(root.CurrentAutomationId, root.CurrentName or win32gui.GetWindowText(h),
                           root.CurrentLocalizedControlType, root.CurrentControlType,
                           (r.left, r.top, r.right, r.bottom), 0, None, h)
                elems.append(re_)
                walk(root, 1, re_, h)
            except Exception:
                pass
        mr = win32gui.GetWindowRect(main)
        return Snapshot(elems, mr, minimized, foreground)


def _toggle(el):
    """Stato di una casella/interruttore (True acceso, False spento, None se non leggibile)."""
    try:
        mod, ia = _uia()
        pat = el.GetCurrentPattern(10015)          # TogglePattern
        if not pat:
            return None
        tp = pat.QueryInterface(mod.IUIAutomationTogglePattern)
        return tp.CurrentToggleState == 1
    except Exception:
        return None


def focus_ableton():
    h = main_window()
    if not h:
        return False
    try:
        if win32gui.IsIconic(h):
            win32gui.ShowWindow(h, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(h)
    except Exception:
        pass
    return True
