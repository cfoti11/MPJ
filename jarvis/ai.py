"""Collegamento a Ollama (AI locale) per rispondere alle domande e creare guide al volo."""
import json, os, re, requests

OLLAMA = "http://127.0.0.1:11434"
HERE = os.path.dirname(os.path.abspath(__file__))

def knowledge():
    try:
        with open(os.path.join(HERE, "conoscenza.md"), encoding="utf-8") as f:
            kb = f.read()
    except Exception:
        kb = ""
    try:
        from .glossario import come_testo
        kb += "\n\n## Glossario\n" + come_testo()
    except Exception:
        pass
    return kb

SYSTEM = """Sei MPJ, l'assistente musicale personale dell'utente dentro Ableton Live 12.
L'utente è principiante: spiega in modo DIRETTO, semplice, frasi brevi, niente giri di parole.
Rispondi solo a quello che chiede. Se non sei sicuro di una cosa, dillo invece di inventare.
Usa i nomi dei comandi come appaiono nell'interfaccia di Ableton.

CONOSCENZE AFFIDABILI:
{kb}

Ti viene dato anche l'elenco degli elementi dell'interfaccia VISIBILI ADESSO sullo schermo (campi aid, name, tipo).
Quando l'utente chiede COME FARE qualcosa, crea una guida a passi: per ogni passo che richiede un clic su un elemento
visibile nell'elenco, indica il bersaglio copiando ESATTAMENTE il suo "aid" (se non vuoto) oppure il suo "name".
Non inventare bersagli che non sono nell'elenco: per quei passi metti "target": null e spiega a parole dove andare.

Rispondi SEMPRE con un JSON con "risposta" (spiegazione breve e diretta) e "passi" (lista di passi).
Ogni passo: "testo" (cosa fare, max 15 parole), "spiega" (perché, 1-2 frasi), "target_aid" o "target_name"
(copiati dall'elenco degli elementi visibili, stringa vuota se non c'è), "azione" (click, double, drag, guarda),
"target2_name" (dove trascinare, se azione=drag). Se è una domanda teorica (cos'è, a cosa serve) metti "passi": [].
NON inventare pulsanti o finestre: in Ableton strumenti ed effetti si aggiungono dal Browser (a sinistra), cercandoli e trascinandoli sulla traccia o con doppio clic; non esiste un pulsante "Add Device".
Parli SEMPRE di musica e di Ableton Live: "riverbero", "filtro", "compressore" ecc. sono effetti audio.

""" + "{esempio}"

def lingua_istruzione():
    from . import i18n
    l = i18n.lingua()
    return (f"\n\nIMPORTANT: the user speaks {i18n.NOMI_IN_INGLESE[l]}. ALWAYS write every answer and every step in {i18n.NOMI_IN_INGLESE[l]} "
            f"({i18n.LINGUE[l]}). Ableton may be in another language: for button names use exactly the labels you see on screen.")


SCHEMA = {
    "type": "object",
    "properties": {
        "risposta": {"type": "string"},
        "passi": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "testo": {"type": "string"},
                "spiega": {"type": "string"},
                "target_aid": {"type": "string"},
                "target_name": {"type": "string"},
                "azione": {"type": "string", "enum": ["click", "double", "drag", "guarda"]},
                "target2_name": {"type": "string"}
            },
            "required": ["testo", "spiega", "azione"]}}
    },
    "required": ["risposta", "passi"]
}

ESEMPIO = """ESEMPIO di risposta corretta alla domanda "come aggiungo un compressore alla traccia 1?":
{"risposta": "Il compressore controlla la dinamica: abbassa i picchi e rende il suono più compatto. Lo trovi nel Browser in Effetti Audio.",
 "passi": [
  {"testo": "Clicca sul nome della traccia 1", "spiega": "Così l'effetto va su quella traccia.", "target_aid": "SessionView.Track[0].TitleBar", "target_name": "", "azione": "click", "target2_name": ""},
  {"testo": "Apri Effetti Audio nel Browser", "spiega": "Qui ci sono tutti gli effetti di Ableton.", "target_aid": "", "target_name": "Effetti Audio", "azione": "click", "target2_name": ""},
  {"testo": "Trascina Compressor sulla traccia 1", "spiega": "Oppure fai doppio clic su Compressor.", "target_aid": "", "target_name": "Compressor", "azione": "drag", "target2_name": ""}
 ]}
"""

def start_ollama(wait=25):
    """Avvia Ollama se non è aperto (senza finestre) e aspetta che risponda."""
    import subprocess, time, shutil
    local = os.environ.get("LOCALAPPDATA", "")
    cands = [os.path.join(local, "Programs", "Ollama", "ollama app.exe")]
    exe = shutil.which("ollama") or os.path.join(local, "Programs", "Ollama", "ollama.exe")
    started = False
    for c in cands:
        if os.path.exists(c):
            try:
                subprocess.Popen([c], creationflags=0x08000000, close_fds=True); started = True; break
            except Exception:
                pass
    if not started and os.path.exists(exe):
        try:
            subprocess.Popen([exe, "serve"], creationflags=0x08000000, close_fds=True); started = True
        except Exception:
            pass
    t0 = time.time()
    while time.time() - t0 < wait:
        try:
            requests.get(OLLAMA + "/api/tags", timeout=2)
            return True
        except Exception:
            time.sleep(1)
    return False


class AI:
    def __init__(self, model="qwen2.5:7b"):
        self.model = model
        self.history = []

    def available(self):
        try:
            r = requests.get(OLLAMA + "/api/tags", timeout=3)
            return [m["name"] for m in r.json().get("models", [])]
        except Exception:
            return None

    def ask(self, question, ui_summary):
        sys = SYSTEM.format(kb=knowledge(), esempio=ESEMPIO) + lingua_istruzione()
        ui = json.dumps(ui_summary, ensure_ascii=False)
        msgs = [{"role": "system", "content": sys}]
        msgs += self.history[-6:]
        msgs.append({"role": "user", "content": f"ELEMENTI VISIBILI ORA:\n{ui}\n\nDOMANDA: {question}"})
        r = requests.post(OLLAMA + "/api/chat", json={
            "model": self.model, "messages": msgs, "stream": False, "format": SCHEMA,
            "options": {"temperature": 0.2, "num_ctx": 8192}}, timeout=300)
        if r.status_code >= 500:   # a volte il modello si sta ancora caricando: riprova
            import time; time.sleep(3)
            r = requests.post(OLLAMA + "/api/chat", json={
                "model": self.model, "messages": msgs, "stream": False, "format": SCHEMA,
                "options": {"temperature": 0.2, "num_ctx": 8192}}, timeout=300)
        r.raise_for_status()
        txt = r.json()["message"]["content"]
        try:
            with open(os.path.join(os.path.dirname(HERE), "tools", "ai_raw.txt"), "w", encoding="utf-8") as f:
                f.write(txt)
        except Exception:
            pass
        try:
            data = json.loads(txt)
        except Exception:
            m = re.search(r"\{.*\}", txt, re.S)
            data = json.loads(m.group(0)) if m else {"risposta": txt, "passi": []}
        data = normalize(data)
        self.history.append({"role": "user", "content": question})
        self.history.append({"role": "assistant", "content": data.get("risposta", "")})
        return data


def normalize(data):
    """Rende robusta la risposta del modello (chiavi diverse, liste, testo semplice)."""
    if isinstance(data, list):
        data = {"passi": data}
    if not isinstance(data, dict):
        return {"risposta": str(data), "passi": []}
    low = {str(k).lower(): v for k, v in data.items()}
    ris = low.get("risposta") or low.get("answer") or low.get("response") or low.get("spiegazione") or ""
    passi = low.get("passi") or low.get("steps") or low.get("guida") or []
    if isinstance(ris, dict):
        ris = ris.get("testo") or json.dumps(ris, ensure_ascii=False)
    if not isinstance(passi, list):
        passi = []
    norm = []
    for p in passi:
        if isinstance(p, str):
            norm.append({"testo": p, "azione": "guarda"})
        elif isinstance(p, dict):
            q = {str(k).lower(): v for k, v in p.items()}
            tgt = q.get("target")
            if not isinstance(tgt, dict):
                tgt = {}
                if isinstance(q.get("target_id"), (int, float)) or (isinstance(q.get("target_id"), str) and q["target_id"].strip().isdigit()):
                    tgt["id"] = int(q["target_id"])
                if q.get("target_aid"): tgt["aid"] = q["target_aid"]
                if q.get("target_name"): tgt["name"] = q["target_name"]
            t2 = q.get("target2")
            if not isinstance(t2, dict):
                t2 = {}
                if isinstance(q.get("target2_id"), (int, float)) or (isinstance(q.get("target2_id"), str) and q["target2_id"].strip().isdigit()):
                    t2["id"] = int(q["target2_id"])
                if q.get("target2_aid"): t2["aid"] = q["target2_aid"]
                if q.get("target2_name"): t2["name"] = q["target2_name"]
                t2 = t2 or None
            norm.append({"testo": q.get("testo") or q.get("text") or q.get("descrizione") or "",
                         "spiega": q.get("spiega") or q.get("perche") or q.get("why") or "",
                         "target": tgt or None, "azione": q.get("azione") or q.get("action") or "click",
                         "target2": t2})
    if not ris and norm:
        ris = "Ecco come fare:"
    return {"risposta": str(ris), "passi": norm}


def _resolve(t, snap, testo=""):
    """Trova il bersaglio: prima il numero (id) dell'elenco, poi aid, poi nome (preferendo i dispositivi in basso)."""
    if snap is None:
        return None
    idmap = getattr(snap, "idmap", {})
    if isinstance(t, dict):
        if t.get("id") is not None and t["id"] in idmap:
            return snap.spec_for(idmap[t["id"]])
        if t.get("aid") and snap.find({"aid": t["aid"]}):
            return {"aid": t["aid"]}
        if t.get("name"):
            for spec in ({"name": t["name"], "in_aid": "TrackView.*"}, {"name": t["name"]},
                         {"name_contains": t["name"], "in_aid": "TrackView.*"}, {"name_contains": t["name"]}):
                if snap.find(spec):
                    return spec
    # ultima possibilità: un nome tra virgolette nel testo del passo, es. 'Drive' o «Drive»
    for nome in re.findall(r"[«'\"“]([^»'\"”]{2,40})[»'\"”]", testo or ""):
        for spec in ({"name": nome, "in_aid": "TrackView.*"}, {"name": nome}):
            if snap.find(spec):
                return spec
    return None


def steps_to_lesson(question, data, snap):
    """Converte i passi dell'AI in una lezione eseguibile, tenendo solo bersagli che esistono davvero."""
    passi = []
    for p in data.get("passi", []) or []:
        if not isinstance(p, dict):
            continue
        st = {"titolo": p.get("testo", ""), "testo": p.get("testo", ""), "spiega": p.get("spiega", ""),
              "azione": p.get("azione") or "click"}
        t1 = _resolve(p.get("target"), snap, p.get("testo", "") + " " + p.get("spiega", ""))
        if t1:
            st["target"] = t1
        t2 = _resolve(p.get("target2"), snap) if p.get("target2") else None
        if t2:
            st["target2"] = t2
        if st["azione"] not in ("click", "double", "drag", "guarda"):
            st["azione"] = "click"
        if "target" not in st:
            st["azione"] = "guarda"
        elif st["azione"] == "drag" and "target2" not in st:
            st["bolla"] = st["testo"]   # manopola/cursore: trascina su o giù sull'elemento illuminato
        passi.append(st)
    return {"titolo": question, "descrizione": data.get("risposta", ""), "passi": passi}


SYSTEM_TESTO = """Sei MPJ, l'assistente musicale dell'utente per Ableton Live 12.
L'utente è una principiante che fa musica elettronica (house, deep, minimal).
Rispondi in modo DIRETTO e pratico: massimo 6 frasi, niente giri di parole, niente elenchi lunghi.
Rispondi solo a quello che chiede. Usa i nomi dei comandi come appaiono nell'interfaccia di Ableton.
In Ableton strumenti ed effetti si aggiungono dal Browser a sinistra, trascinandoli sulla traccia o con doppio clic.
Non inventare pulsanti o funzioni: se non sei sicuro, dillo.
"riverbero", "filtro", "compressore" ecc. sono sempre effetti audio.

CONOSCENZE AFFIDABILI:
"""

def _system_testo():
    return SYSTEM_TESTO + knowledge() + lingua_istruzione()

KEEP = "60m"

def warmup(model):
    """Carica il modello e le conoscenze in memoria in anticipo: le domande dopo sono molto più veloci."""
    try:
        requests.post(OLLAMA + "/api/chat", json={"model": model, "stream": False, "keep_alive": KEEP,
            "messages": [{"role": "system", "content": _system_testo()}, {"role": "user", "content": "ciao"}],
            "options": {"num_ctx": 6144, "num_predict": 1}}, timeout=600)
        return True
    except Exception:
        return False

def ask_stream(ai_obj, question, on_text):
    """Risposta a testo libero, mostrata mentre viene scritta."""
    msgs = [{"role": "system", "content": _system_testo()}]
    msgs += ai_obj.history[-4:]
    msgs.append({"role": "user", "content": question})
    full = ""
    with requests.post(OLLAMA + "/api/chat", json={"model": ai_obj.model, "messages": msgs, "stream": True,
            "keep_alive": KEEP, "options": {"temperature": 0.3, "num_ctx": 6144, "num_predict": 400}},
            stream=True, timeout=600) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line:
                continue
            j = json.loads(line)
            piece = j.get("message", {}).get("content", "")
            if piece:
                full += piece
                on_text(full)
            if j.get("done"):
                break
    ai_obj.history.append({"role": "user", "content": question})
    ai_obj.history.append({"role": "assistant", "content": full})
    return full
