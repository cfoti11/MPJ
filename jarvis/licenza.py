"""Licenza di MPJ: versione Gratuita o Pro.
Due tipi di codice:
 - codici firmati da te (iniziano con "MPJ1-"): per tester, regali, licenze a vita o con scadenza. Si verificano offline.
 - codici di abbonamento venduti con Lemon Squeezy: si verificano online (ogni tanto), con 7 giorni di tolleranza offline.
"""
import base64, json, time, datetime, platform, threading
from . import ed25519, config
from .i18n import T

# Chiave PUBBLICA (si può distribuire). La chiave privata resta solo sul tuo PC (tools/licenze), mai nell'app.
CHIAVE_PUBBLICA = base64.b64decode("4F8met5Jz+WVOUCCecTWYeq/IObluMa2tQv9rcFQxBQ=")

# Lemon Squeezy (da compilare quando apri il negozio): numero del negozio e dei prodotti MPJ Pro
LS_STORE_ID = None        # es. 123456
LS_PRODUCT_IDS = []       # es. [654321]
URL_ACQUISTO = ""         # pagina dove si compra MPJ Pro
TOLLERANZA_OFFLINE = 7 * 24 * 3600

# FASE BETA: tutto gratis e sbloccato per tutti. Quando vuoi far pagare metti False (e ricrea l'installer).
BETA = True

# Cosa fa parte di Pro (un solo posto da cambiare)
PRO = {
    "lezioni_avanzate": True,   # lezioni con "pro": true
    "ai_online": True,          # Gemini / Claude
    "voce": True,               # tasto 🎤
}


def _b32dec(s):
    s = s.replace("-", "").upper()
    s += "=" * (-len(s) % 8)
    return base64.b32decode(s)


def leggi_codice_firmato(codice):
    """Restituisce i dati del codice se la firma è valida, altrimenti None."""
    try:
        raw = _b32dec(codice.strip()[5:])
        payload, sig = raw[:-64], raw[-64:]
        if not ed25519.verifica(CHIAVE_PUBBLICA, payload, sig):
            return None
        return json.loads(payload.decode())
    except Exception:
        return None


def _scaduto(scad):
    if not scad:
        return False
    try:
        return datetime.date.fromisoformat(scad) < datetime.date.today()
    except Exception:
        return True


class Licenza:
    def __init__(self, settings, save):
        self.s, self.save = settings, save

    # ---- stato ----
    def dati(self):
        return self.s.get("licenza") or {}

    def is_pro(self):
        if BETA or not config.FROZEN:
            return True       # beta o versione di sviluppo: tutto sbloccato
        d = self.dati()
        if d.get("tipo") == "firmata":
            info = leggi_codice_firmato(self._codice())
            return bool(info) and not _scaduto(info.get("s"))
        if d.get("tipo") == "abbonamento":
            return d.get("attiva") and time.time() - d.get("ultimo_ok", 0) < TOLLERANZA_OFFLINE
        return False

    def puo(self, funzione):
        return (not PRO.get(funzione)) or self.is_pro()

    def descrizione(self):
        if BETA:
            return T("lic_beta")
        if not config.FROZEN:
            return T("lic_dev")
        d = self.dati()
        if not self.is_pro():
            if d.get("tipo"):
                return T("lic_scaduta")
            return T("lic_free")
        if d.get("tipo") == "firmata":
            info = leggi_codice_firmato(self._codice()) or {}
            return f"{T('lic_pro')} ({info.get('n', '')}) · " + (T("lic_fino", d=info["s"]) if info.get("s") else T("lic_vita"))
        return f"{T('lic_pro')} ({T('lic_abbonamento')})" + (" · " + T("lic_rinnovo", d=d["scadenza"][:10]) if d.get("scadenza") else "")

    def _codice(self):
        from .claude_ai import decifra
        enc = self.dati().get("codice_enc")
        return decifra(enc) if enc else ""

    # ---- attivazione ----
    def attiva(self, codice):
        """Restituisce (ok, messaggio)."""
        from .claude_ai import cifra
        codice = codice.strip()
        if codice.upper().startswith("MPJ1-"):
            info = leggi_codice_firmato(codice)
            if not info:
                return False, T("lic_non_valido")
            if _scaduto(info.get("s")):
                return False, T("lic_codice_scaduto")
            self.s["licenza"] = {"tipo": "firmata", "codice_enc": cifra(codice)}
            self.save(self.s)
            return True, self.descrizione()
        return self._attiva_ls(codice, cifra)

    def _attiva_ls(self, codice, cifra):
        import requests
        try:
            r = requests.post("https://api.lemonsqueezy.com/v1/licenses/activate", timeout=20,
                              headers={"Accept": "application/json"},
                              data={"license_key": codice, "instance_name": platform.node() or "PC"})
            j = r.json()
        except Exception as e:
            return False, T("lic_offline", err=e)
        if not j.get("activated") and not j.get("valid"):
            return False, j.get("error") or T("lic_non_valido")
        meta = j.get("meta") or {}
        if LS_STORE_ID and meta.get("store_id") != LS_STORE_ID:
            return False, T("lic_altro")
        if LS_PRODUCT_IDS and meta.get("product_id") not in LS_PRODUCT_IDS:
            return False, T("lic_altro")
        lk = j.get("license_key") or {}
        self.s["licenza"] = {"tipo": "abbonamento", "codice_enc": cifra(codice),
                             "istanza": (j.get("instance") or {}).get("id"),
                             "attiva": lk.get("status") in ("active", None), "scadenza": lk.get("expires_at") or "",
                             "ultimo_ok": time.time()}
        self.save(self.s)
        return True, self.descrizione()

    def ricontrolla(self):
        """Per gli abbonamenti: verifica online in sottofondo (all'avvio)."""
        d = self.dati()
        if d.get("tipo") != "abbonamento":
            return
        def work():
            import requests
            try:
                r = requests.post("https://api.lemonsqueezy.com/v1/licenses/validate", timeout=20,
                                  headers={"Accept": "application/json"},
                                  data={"license_key": self._codice(), "instance_id": d.get("istanza") or ""})
                j = r.json()
                lk = j.get("license_key") or {}
                d["attiva"] = bool(j.get("valid")) and lk.get("status") == "active"
                d["scadenza"] = lk.get("expires_at") or d.get("scadenza", "")
                d["ultimo_ok"] = time.time() if d["attiva"] else d.get("ultimo_ok", 0)
                self.s["licenza"] = d
                self.save(self.s)
            except Exception:
                pass   # offline: vale la tolleranza di 7 giorni
        threading.Thread(target=work, daemon=True).start()

    def disattiva(self):
        self.s.pop("licenza", None)
        self.save(self.s)
