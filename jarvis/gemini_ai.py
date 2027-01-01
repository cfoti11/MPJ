"""Cervello opzionale gratuito: Google Gemini (API di Google AI Studio). Vede lo schermo come Claude."""
import json, re, requests
from . import ai as ai_mod
from .claude_ai import ISTRUZIONI, screenshot_b64, cifra, decifra  # stesse istruzioni e stessa cifratura

BASE = "https://generativelanguage.googleapis.com/v1beta"
PREFERITI = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash",
             "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-2.5-flash", "gemini-2.5-flash-lite"]
MODELLI = PREFERITI[:]


def _limite(r):
    """Per una risposta 429: (secondi da aspettare indicati da Google o None, True se è finito il limite del giorno)."""
    try:
        err = r.json().get("error", {}) or {}
    except Exception:
        return None, False
    secs, giorno = None, False
    for d in err.get("details") or []:
        tipo = str(d.get("@type", ""))
        if tipo.endswith("RetryInfo"):
            m = re.match(r"([\d.]+)s", str(d.get("retryDelay", "")))
            if m:
                secs = float(m.group(1))
        if tipo.endswith("QuotaFailure"):
            for v in d.get("violations") or []:
                q = (str(v.get("quotaId", "")) + str(v.get("quotaMetric", ""))).lower()
                if "perday" in q or "per_day" in q:
                    giorno = True
    if secs is None:
        m = re.search(r"retry in ([\d.]+)\s*s", str(err.get("message", "")), re.I)
        if m:
            secs = float(m.group(1))
    return secs, giorno


def _ver(name):
    m = re.search(r"gemini-(\d+)\.(\d+)", name)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


class GeminiAI:
    def __init__(self, key, model, alternative=None):
        self.key, self.model = key, model
        self.alternative = alternative or []     # altri modelli disponibili per questa chiave
        self.history = []
        self.avviso = None                       # funzione(testo) per mostrare all'utente cosa sta succedendo
        self._giorno = False                     # l'ultima risposta era "finite le richieste di oggi"

    def _avvisa(self, chiave, **kw):
        if self.avviso:
            try:
                from .i18n import T
                self.avviso(T(chiave, **kw))
            except Exception:
                pass

    def _h(self):
        return {"x-goog-api-key": self.key, "content-type": "application/json"}

    @staticmethod
    def _err(r):
        try:
            return r.json().get("error", {}).get("message", r.text[:200])
        except Exception:
            return r.text[:200]

    def list_models(self):
        """Modelli Flash disponibili per questa chiave, dal più nuovo."""
        r = requests.get(BASE + "/models?pageSize=200", headers=self._h(), timeout=20)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        out = []
        for m in r.json().get("models", []):
            n = m.get("name", "").replace("models/", "")
            if "generateContent" not in m.get("supportedGenerationMethods", []):
                continue
            if "flash" not in n or any(x in n for x in ("live", "tts", "image", "audio", "embedding", "omni", "translate")):
                continue
            out.append(n)
        out.sort(key=lambda n: (_ver(n), "lite" not in n, "preview" not in n, "exp" not in n), reverse=True)
        return out

    def _call(self, model, body, timeout=60):
        return requests.post(f"{BASE}/models/{model}:generateContent", headers=self._h(), json=body, timeout=timeout)

    def _call_resiliente(self, body):
        """Se Gemini è sovraccarico (503/500) o al limite (429): aspetta quanto dice Google e riprova,
        oppure, se sono finite le richieste di oggi, passa subito a un altro modello."""
        import time
        occupato = (429, 500, 503)
        self._giorno = False
        try:
            r = self._call(self.model, body)
        except requests.RequestException:
            r = None
        if r is not None and r.status_code == 200:
            return r
        riprova = r is None or r.status_code in (500, 503)
        attesa = 1.5
        if r is not None and r.status_code == 429:
            secs, giorno = _limite(r)
            if giorno:
                self._giorno = True
                self._avvisa("ai_fine_giorno", m=self.model)
            elif secs is None or secs <= 45:
                riprova = True
                if secs:
                    attesa = secs + 0.5
                    self._avvisa("ai_attesa", s=int(round(secs + 0.5)))
        if riprova:
            time.sleep(attesa)
            try:
                r = self._call(self.model, body)
                if r.status_code == 200:
                    return r
                if r.status_code == 429:
                    self._giorno = _limite(r)[1]
            except requests.RequestException:
                r = None
        if r is not None and r.status_code not in occupato + (404,):
            return r                     # errore vero (chiave sbagliata ecc.): inutile insistere
        prova = []
        for m in self.alternative + PREFERITI:
            if m != self.model and m not in prova:
                prova.append(m)
        for alt in prova[:5]:
            try:
                r2 = self._call(alt, body, timeout=45)
            except requests.RequestException:
                continue
            if r2.status_code == 200:
                self.model = alt
                self._giorno = False
                return r2
            r = r2
            if r2.status_code == 429:
                self._giorno = self._giorno and _limite(r2)[1]
            else:
                self._giorno = False
        if r is None:
            raise RuntimeError("timeout")
        return r

    def test(self):
        body = {"contents": [{"role": "user", "parts": [{"text": "ciao"}]}], "generationConfig": {"maxOutputTokens": 5}}
        r = self._call(self.model, body)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        return True

    def testo(self, prompt, json_out=False):
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 8000}}
        if json_out:
            body["generationConfig"]["responseMimeType"] = "application/json"
        r = self._call(self.model, body)
        if r.status_code != 200:
            raise RuntimeError(self._err(r))
        cand = (r.json().get("candidates") or [{}])[0]
        return "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))

    def ask(self, question, ui_summary):
        parts = []
        img = screenshot_b64()
        if img:
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": img}})
        parts.append({"text": "ELEMENTI VISIBILI ORA:\n" + json.dumps(ui_summary, ensure_ascii=False) + "\n\nDOMANDA: " + question})
        contents = []
        for h in self.history[-6:]:
            contents.append({"role": "user" if h["role"] == "user" else "model", "parts": [{"text": h["content"]}]})
        contents.append({"role": "user", "parts": parts})
        body = {"system_instruction": {"parts": [{"text": ISTRUZIONI + ai_mod.knowledge() + ai_mod.lingua_istruzione()}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2000, "responseMimeType": "application/json"}}
        r = self._call_resiliente(body)
        if r.status_code != 200:
            raise RuntimeError("quota_giorno" if self._giorno else self._err(r))
        cand = (r.json().get("candidates") or [{}])[0]
        txt = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))
        m = re.search(r"\{.*\}", txt, re.S)
        try:
            data = json.loads(m.group(0)) if m else {"risposta": txt, "passi": []}
        except Exception:
            data = {"risposta": txt, "passi": []}
        data = ai_mod.normalize(data)
        self.history.append({"role": "user", "content": question})
        self.history.append({"role": "assistant", "content": data.get("risposta", "")})
        return data


def transcribe(key, model, wav_bytes):
    """Trasforma la voce in testo con Gemini (capisce anche i nomi inglesi di Ableton)."""
    import base64
    prompt = ("Transcribe exactly what the person says in this audio, in the language they speak (do not translate). "
              "It is about Ableton Live and music production: spell names correctly, e.g. Saturator, Drift, Wavetable, "
              "Operator, Drum Rack, Simpler, Compressor, Glue Compressor, EQ Eight, Auto Filter, Reverb, Delay, Echo, "
              "Magenta, sidechain, clip, slot, BPM, kick, hi-hat. Reply ONLY with the transcribed text, no comments. "
              "If no words can be heard, reply with an empty string.")
    body = {"contents": [{"role": "user", "parts": [
                {"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(wav_bytes).decode()}},
                {"text": prompt}]}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": 300}}
    h = {"x-goog-api-key": key, "content-type": "application/json"}
    last = None
    for m in [model] + [x for x in PREFERITI if x != model]:
        r = requests.post(f"{BASE}/models/{m}:generateContent", headers=h, json=body, timeout=60)
        if r.status_code == 200:
            cand = (r.json().get("candidates") or [{}])[0]
            return "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought")).strip()
        last = r
        if r.status_code not in (404, 429, 503):
            break
    raise RuntimeError(GeminiAI._err(last))
