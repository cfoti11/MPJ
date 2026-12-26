"""Motore delle lezioni guidate: passi, bersagli da illuminare, verifica del passo fatto."""
import json, os, re, glob
from .mouse import inside

from . import config
from .i18n import T
BASE = config.APP_DIR
DIR = config.LEZIONI_DIR


def load_all():
    """Lezioni incluse nell'app + eventuali lezioni aggiornate in AppData (stesso nome file = sostituisce)."""
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(DIR, "*.json"))}
    files.update({os.path.basename(f): f for f in glob.glob(os.path.join(config.LEZIONI_UTENTE_DIR, "*.json"))})
    from . import i18n
    lang = i18n.lingua()
    out = []
    for f in [files[k] for k in sorted(files)]:
        try:
            with open(f, encoding="utf-8") as fh:
                d = json.load(fh)
            d["_file"] = f
            if lang != "it":
                traduci(d, os.path.basename(f), lang)
            out.append(d)
        except Exception as e:
            out.append({"titolo": f"(errore in {os.path.basename(f)})", "descrizione": str(e), "passi": [], "_file": f})
    return out


def traduci(d, nome, lang):
    """Applica la traduzione della lezione (lezioni/i18n/<lingua>/<file>.json, o quella fatta dall'AI in AppData)."""
    cands = [os.path.join(config.DATA_DIR, "lezioni_tradotte", lang, nome), os.path.join(DIR, "i18n", lang, nome)]
    if lang not in ("en",):
        cands.append(os.path.join(DIR, "i18n", "en", nome))      # altrimenti inglese
    for c in cands:
        if os.path.exists(c):
            try:
                with open(c, encoding="utf-8") as fh:
                    tr = json.load(fh)
            except Exception:
                continue
            for k in ("titolo", "descrizione", "fine"):
                if tr.get(k):
                    d[k] = tr[k]
            if tr.get("bolla_alt"):
                for st in d.get("passi", []):
                    for alt in st.get("target_alt", []) or []:
                        if alt.get("bolla"):
                            alt["bolla"] = tr["bolla_alt"]
            for st, t in zip(d.get("passi", []), tr.get("passi", [])):
                for k in ("testo", "spiega", "bolla", "se_non_vedo"):
                    if t.get(k) is not None:
                        st[k] = t[k]
            return True
    return False


def cond_true(cond, snap, start, vars):
    if not cond or snap is None:
        return False
    if "tutti" in cond:
        return all(cond_true(c, snap, start, vars) for c in cond["tutti"])
    if "uno" in cond:
        return any(cond_true(c, snap, start, vars) for c in cond["uno"])
    if "esiste" in cond:
        return snap.find(cond["esiste"], vars) is not None
    if "non_esiste" in cond:
        return snap.find(cond["non_esiste"], vars) is None
    if "aumenta" in cond:
        key = json.dumps(cond["aumenta"], sort_keys=True)
        return snap.count(cond["aumenta"], vars) > start.get("count:" + key, 10**9)
    if "diminuisce" in cond:
        key = json.dumps(cond["diminuisce"], sort_keys=True)
        return snap.count(cond["diminuisce"], vars) < start.get("count:" + key, -1)
    if "cambia" in cond:
        key = json.dumps(cond["cambia"], sort_keys=True)
        e = snap.find(cond["cambia"], vars)
        return e is not None and e.name != start.get("name:" + key)
    if "attivo" in cond:          # {"attivo": spec} -> la casella è accesa (None se non si sa)
        e = snap.find(cond["attivo"], vars)
        return None if e is None or e.on is None else e.on
    if "nome_contiene" in cond:   # {"nome_contiene": [spec, "testo"]}
        spec, txt = cond["nome_contiene"]
        e = snap.find(spec, vars)
        return e is not None and txt.lower() in e.name.lower()
    return False


def _collect(cond, snap, start, vars):
    """Memorizza lo stato iniziale necessario alle condizioni 'aumenta'/'cambia'."""
    if not cond or snap is None:
        return
    for k in ("tutti", "uno"):
        for c in cond.get(k, []):
            _collect(c, snap, start, vars)
    for k in ("aumenta", "diminuisce"):
        if k in cond:
            start["count:" + json.dumps(cond[k], sort_keys=True)] = snap.count(cond[k], vars)
    if "cambia" in cond:
        e = snap.find(cond["cambia"], vars)
        start["name:" + json.dumps(cond["cambia"], sort_keys=True)] = e.name if e else None


class Runner:
    """Esegue una lezione passo per passo."""
    def __init__(self, lesson):
        self.lesson = lesson
        self.steps = lesson.get("passi", [])
        self.i = 0
        self.vars = dict(lesson.get("variabili", {}))
        self.start = {}
        self.started = False
        self.done = False
        self.used_spec = None

    @property
    def step(self):
        return self.steps[self.i] if 0 <= self.i < len(self.steps) else None

    def begin_step(self, snap):
        self.start = {}
        st = self.step
        if st:
            _collect(st.get("attendi"), snap, self.start, self.vars)
            _collect(st.get("salta_se"), snap, self.start, self.vars)
        self.started = True

    def goto(self, i, snap):
        self.i = max(0, min(i, len(self.steps)))
        self.done = self.i >= len(self.steps)
        self.started = False
        if not self.done:
            self.begin_step(snap)

    def targets(self, snap):
        st = self.step
        if not st or snap is None:
            return None, None
        self.used_spec = st.get("target")
        t1 = snap.find(st["target"], self.vars) if st.get("target") else None
        if t1 is None and st.get("target_alt"):
            for alt in st["target_alt"]:
                t1 = snap.find(alt, self.vars)
                if t1:
                    self.used_spec = alt
                    break
        t2 = snap.find(st["target2"], self.vars) if st.get("target2") else None
        return t1, t2

    def check(self, snap, mouse_events):
        """True se il passo corrente è completato."""
        st = self.step
        if not st or snap is None:
            return False
        if not self.started:
            self.begin_step(snap)
            return False
        if st.get("salta_se") and cond_true(st["salta_se"], snap, self.start, self.vars):
            return True
        if st.get("attendi"):
            r = cond_true(st["attendi"], snap, self.start, self.vars)
            if r is not None:
                return r
            # stato non leggibile: si va avanti con il clic, come prima
        az = st.get("azione", "click")
        t1, t2 = self.targets(snap)
        for kind, a, b in mouse_events:
            if az == "click" and kind in ("click", "double") and t1 and inside(a, t1.rect):
                return True
            if az == "double" and kind == "double" and t1 and inside(a, t1.rect):
                return True
            if az == "drag" and kind == "drag" and t1 and inside(a, t1.rect, 10) and (t2 is None or inside(b, t2.rect, 14)):
                return True
        return False


_PREFIX = (("SessionView", "sessione"), ("ArrangementView", "arrangiamento"),
           ("TrackView", "dispositivi"), ("ClipDetailView", "clip"))

def infer_req(step):
    """Capisce da solo quale vista serve al passo (Sessione/Arrangiamento, Dispositivi/Clip)."""
    if "richiede" in step:
        return step["richiede"]
    found = []
    def scan(o):
        if isinstance(o, dict):
            for v in o.values(): scan(v)
        elif isinstance(o, list):
            for v in o: scan(v)
        elif isinstance(o, str):
            for pre, name in _PREFIX:
                if pre in o and name not in found:
                    found.append(name)
    scan(step.get("target"))
    scan(step.get("target2"))
    return found[0] if found else None


def requirement_hint(req, snap):
    """Se la vista giusta non è aperta: (rect da illuminare, testo bolla, testo avviso). Altrimenti None."""
    if not req or req == "nessuna" or snap is None:
        return None
    has = lambda aid: snap.find({"aid": aid}) is not None
    if req == "sessione" and not has("SessionView"):
        e = snap.find({"aid": "ArrangementView"})
        return (e.rect if e else None, T("tab_hint"), T("tab_warn"))
    if req == "arrangiamento" and not has("ArrangementView"):
        e = snap.find({"aid": "SessionView"})
        return (e.rect if e else None, T("tab_hint_arr"), T("tab_warn_arr"))
    if req == "dispositivi" and not has("TrackView"):
        e = snap.find({"aid": "ClipDetailView"})
        if e:
            return (e.rect, T("st_hint_dev"), T("st_warn_dev"))
        return (None, "", T("warn_seleziona_traccia"))
    if req == "clip" and not has("ClipDetailView"):
        e = snap.find({"aid": "TrackView"})
        if e:
            return (e.rect, T("st_hint_clip"), T("st_warn_clip"))
        return (None, "", T("warn_doppio_clip"))
    return None
