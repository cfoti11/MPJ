"""Cervello opzionale: Claude (API di Anthropic). Vede lo schermo di Ableton e crea guide precise."""
import base64, json, re, requests
from . import ai as ai_mod

API = "https://api.anthropic.com/v1/messages"
MODELLI = ["claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5"]

ISTRUZIONI = """Sei MPJ, l'assistente musicale personale dell'utente dentro Ableton Live 12.
L'utente è principiante e fa musica elettronica.
Spiega in modo DIRETTO e semplice, frasi brevi. Rispondi solo a quello che chiede, senza divagare.
Usa i nomi dei comandi esattamente come appaiono sullo schermo.

Ricevi: uno screenshot dello schermo, e l'elenco degli elementi dell'interfaccia di Ableton visibili ora.
Ogni elemento ha: "id" (numero), "name" (nome), "tipo", e a volte "aid" (identificativo) e "disp" (il dispositivo,
es. "Saturator", a cui appartiene la manopola). Guarda lo screenshot per capire la situazione
(quale vista è aperta, quali tracce e dispositivi ci sono). Se ci sono più dispositivi uguali, scegli quello giusto con "disp" e la posizione.

Quando l'utente chiede COME FARE qualcosa, crea una guida a passi. Per ogni passo che riguarda un elemento dell'elenco
(pulsante, manopola, cursore, voce del Browser, traccia…), metti il suo numero in "target_id": MPJ lo illuminerà sullo schermo.
IMPORTANTE: metti sempre "target_id" quando l'elemento è nell'elenco, anche per le manopole da girare.
Se l'elemento non è nell'elenco metti "target_id": -1 e spiega a parole dove andare.
Azioni: "click" (clic), "double" (doppio clic), "drag" (trascinare: per le manopole e i cursori = trascina su/giù;
per portare un dispositivo dal Browser su una traccia metti in "target2_id" il numero di dove lasciarlo), "guarda" (solo da guardare o tasti della tastiera).

Rispondi SOLO con un oggetto JSON, senza testo prima o dopo:
{"risposta": "spiegazione breve e diretta",
 "passi": [{"testo": "cosa fare (max 15 parole)", "spiega": "perché / cosa succede (1-2 frasi)",
            "target_id": 12, "azione": "click|double|drag|guarda", "target2_id": -1}]}
Per domande teoriche (cos'è, a cosa serve) metti "passi": [].

Conoscenze di riferimento (affidabili):
"""


def screenshot_b64(max_w=1400):
    try:
        import mss, numpy as np, cv2
        with mss.mss() as m:
            img = np.array(m.grab(m.monitors[1]))[:, :, :3]
        h, w = img.shape[:2]
        if w > max_w:
            img = cv2.resize(img, (max_w, int(h * max_w / w)), interpolation=cv2.INTER_AREA)
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return base64.b64encode(buf.tobytes()).decode() if ok else None
    except Exception:
        return None


class ClaudeAI:
    def __init__(self, key, model):
        self.key, self.model = key, model
        self.history = []

    def test(self):
        r = requests.post(API, headers=self._h(), json={"model": self.model, "max_tokens": 5,
                          "messages": [{"role": "user", "content": "ciao"}]}, timeout=30)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        return True

    def _h(self):
        return {"x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"}

    @staticmethod
    def _err(r):
        try:
            return r.json().get("error", {}).get("message", r.text[:200])
        except Exception:
            return r.text[:200]

    def testo(self, prompt, json_out=False):
        r = requests.post(API, headers=self._h(), json={"model": self.model, "max_tokens": 8000,
                          "messages": [{"role": "user", "content": prompt}]}, timeout=180)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        return "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")

    def ask(self, question, ui_summary):
        content = []
        img = screenshot_b64()
        if img:
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img}})
        content.append({"type": "text", "text": "ELEMENTI VISIBILI ORA:\n" + json.dumps(ui_summary, ensure_ascii=False)
                        + "\n\nDOMANDA: " + question})
        msgs = self.history[-6:] + [{"role": "user", "content": content}]
        r = requests.post(API, headers=self._h(), json={
            "model": self.model, "max_tokens": 1500,
            "system": ISTRUZIONI + ai_mod.knowledge() + ai_mod.lingua_istruzione(),
            "messages": msgs}, timeout=120)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        txt = "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")
        m = re.search(r"\{.*\}", txt, re.S)
        try:
            data = json.loads(m.group(0)) if m else {"risposta": txt, "passi": []}
        except Exception:
            data = {"risposta": txt, "passi": []}
        data = ai_mod.normalize(data)
        self.history.append({"role": "user", "content": question})
        self.history.append({"role": "assistant", "content": data.get("risposta", "")})
        return data


# --- chiave salvata in modo cifrato con Windows (solo il tuo utente può leggerla) ---
def cifra(testo):
    import win32crypt
    return base64.b64encode(win32crypt.CryptProtectData(testo.encode(), "jarvis", None, None, None, 0)).decode()

def decifra(b64):
    import win32crypt
    try:
        return win32crypt.CryptUnprotectData(base64.b64decode(b64), None, None, None, 0)[1].decode()
    except Exception:
        return ""
