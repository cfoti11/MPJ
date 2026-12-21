"""Percorsi e informazioni di MPJ. Funziona sia dalla cartella del progetto sia dalla versione installata (.exe)."""
import os, sys, json, uuid, shutil

NOME = "MPJ"
NOME_ESTESO = "MPJ"
VERSIONE = "0.9.0-beta"

FROZEN = getattr(sys, "frozen", False)
# Risorse (lezioni, conoscenze): dentro l'installazione
APP_DIR = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Dati dell'utente (impostazioni, chiavi, segnalazioni):
# - versione installata: in AppData\MPJ, così sopravvivono agli aggiornamenti
# - versione di sviluppo: nella cartella "dati" del progetto (il Python dello Store sposterebbe AppData altrove)
if FROZEN:
    DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), NOME)
else:
    DATA_DIR = os.path.join(APP_DIR, "dati")
os.makedirs(DATA_DIR, exist_ok=True)

LEZIONI_DIR = os.path.join(APP_DIR, "lezioni")
LEZIONI_UTENTE_DIR = os.path.join(DATA_DIR, "lezioni")       # lezioni aggiornate/scaricate
SETTINGS = os.path.join(DATA_DIR, "impostazioni.json")
ERRORI = os.path.join(DATA_DIR, "errore.txt")
SEGNALAZIONI = os.path.join(DATA_DIR, "segnalazioni.jsonl")

# canale di collaudo (solo sviluppo): attivo se esiste tools/debug.flag nella cartella del progetto
TOOLS_DIR = os.path.join(APP_DIR, "tools")
DEBUG = (not FROZEN) and os.path.exists(os.path.join(TOOLS_DIR, "debug.flag"))


def resource(*parts):
    return os.path.join(APP_DIR, *parts)


def migra_vecchie_impostazioni():
    """Copia le impostazioni della prima versione (cartella del progetto) in AppData, una sola volta."""
    old = os.path.join(APP_DIR, "impostazioni.json")
    if not os.path.exists(SETTINGS) and os.path.exists(old):
        try:
            shutil.copy(old, SETTINGS)
        except Exception:
            pass


def install_id(settings):
    """Numero casuale anonimo di questa installazione (non contiene dati personali)."""
    if not settings.get("id_installazione"):
        settings["id_installazione"] = uuid.uuid4().hex
    return settings["id_installazione"]
