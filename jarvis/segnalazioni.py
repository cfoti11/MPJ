"""Segnalazioni anonime degli errori, per migliorare MPJ.
Si salvano sempre in locale (AppData/MPJ/segnalazioni.jsonl). Si inviano online SOLO se l'utente ha dato il consenso
e se è configurato un indirizzo di raccolta (ENDPOINT). Mai screenshot, domande scritte o nomi di progetti."""
import json, os, sys, time, threading, platform, hashlib, traceback
from . import config

# Indirizzo a cui inviare le segnalazioni (es. un DSN di Sentry o un proprio server). Vuoto = solo in locale.
ENDPOINT = ""
SENTRY_DSN = "https://f820e1f03c3c851706e2df4a4d99939e@o4512670551441408.ingest.de.sentry.io/4512670570905680"

_settings = {}
_ultime = {}


def init(settings):
    global _settings
    _settings = settings
    config.install_id(settings)
    sys.excepthook = _excepthook
    threading.excepthook = lambda a: _excepthook(a.exc_type, a.exc_value, a.exc_traceback)


def consenso():
    return bool(_settings.get("telemetria"))


def _base():
    return {"app": config.NOME, "versione": config.VERSIONE, "id": _settings.get("id_installazione", ""),
            "windows": platform.version(), "ableton": _settings.get("_ableton", ""), "t": int(time.time())}


def invia(tipo, **dati):
    """Registra un evento. Gli eventi uguali vengono contati una volta ogni 10 minuti."""
    ev = _base(); ev["tipo"] = tipo; ev.update(dati)
    firma = hashlib.md5(json.dumps({"tipo": tipo, **dati}, sort_keys=True, default=str).encode()).hexdigest()
    if time.time() - _ultime.get(firma, 0) < 600:
        return
    _ultime[firma] = time.time()
    try:
        with open(config.SEGNALAZIONI, "a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False, default=str) + "\n")
    except Exception:
        pass
    if consenso() and (ENDPOINT or SENTRY_DSN):
        threading.Thread(target=_post, args=(ev,), daemon=True).start()


def _post(ev):
    try:
        import requests
        if SENTRY_DSN:
            _sentry(ev)
        elif ENDPOINT:
            requests.post(ENDPOINT, json=ev, timeout=10)
    except Exception:
        pass


def _sentry(ev):
    """Invio minimo a Sentry tramite la sua API 'store' (senza librerie extra)."""
    import requests, re, uuid
    m = re.match(r"https://([^@]+)@([^/]+)/(\d+)", SENTRY_DSN)
    if not m:
        return
    key, host, proj = m.groups()
    body = {"event_id": uuid.uuid4().hex, "platform": "python", "level": "error" if ev["tipo"] == "crash" else "warning",
            "release": f"{config.NOME}@{config.VERSIONE}", "user": {"id": ev.get("id")},
            "message": ev.get("messaggio") or ev["tipo"],
            "culprit": _dettaglio(ev), "tags": {"tipo": ev["tipo"], "ableton": ev.get("ableton", "")},
            "extra": ev}
    requests.post(f"https://{host}/api/{proj}/store/", json=body, timeout=10,
                  headers={"X-Sentry-Auth": f"Sentry sentry_version=7, sentry_key={key}, sentry_client=mpj/{config.VERSIONE}"})


def _dettaglio(ev):
    """Riga breve mostrata sotto il titolo in Sentry (al posto di «No error message»)."""
    salta = {"app", "versione", "id", "windows", "ableton", "t", "tipo", "traccia"}
    parti = [f"{k}={v}" for k, v in ev.items() if k not in salta and v not in (None, "")]
    return (", ".join(parti) or ev["tipo"])[:200]


def _excepthook(tp, val, tb):
    testo = "".join(traceback.format_exception(tp, val, tb))
    try:
        with open(config.ERRORI, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + testo + "\n")
    except Exception:
        pass
    # percorsi dei file anonimizzati (niente nome utente)
    anon = testo.replace(os.path.expanduser("~"), "~")
    msg = f"{tp.__name__}: {val}".replace(os.path.expanduser("~"), "~")
    invia("crash", messaggio=msg[:300], traccia=anon[-4000:])
