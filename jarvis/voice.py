"""Voce di MPJ (sintesi vocale di Windows, voce italiana se presente)."""
import threading, queue

class Voice:
    def __init__(self):
        self.enabled = False
        self.q = queue.Queue()
        self.ok = None
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            import pythoncom, win32com.client
            pythoncom.CoInitialize()
            sp = win32com.client.Dispatch("SAPI.SpVoice")
            from . import i18n
            chiavi = {"it": ["ital", "elsa", "cosimo", "it-it"], "en": ["english", "en-us", "en-gb", "zira", "david"],
                      "de": ["german", "deutsch", "de-de", "hedda", "katja", "stefan"], "es": ["spanish", "español", "es-es", "es-mx", "helena", "laura"],
                      "fr": ["french", "français", "fr-fr", "hortense", "julie", "paul"]}.get(i18n.lingua(), [])
            voices = sp.GetVoices()
            for i in range(voices.Count):
                v = voices.Item(i)
                d = v.GetDescription().lower()
                if any(c in d for c in chiavi):
                    sp.Voice = v
                    break
            sp.Rate = 1
            self.ok = True
        except Exception:
            self.ok = False
            return
        while True:
            text = self.q.get()
            try:
                sp.Speak(text, 3)   # 1=async + 2=purge: interrompe la frase precedente
            except Exception:
                pass

    def say(self, text):
        if self.enabled and text:
            self.q.put(text)

    def stop(self):
        if self.ok:
            self.q.put("")
