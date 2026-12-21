"""Controlla se i plugin richiesti da una lezione sono installati (es. Magenta Studio)."""
import os, re, glob

URL_MAGENTA = "https://magenta.tensorflow.org/studio"


def cartelle_user_library():
    """Tutte le possibili User Library di Ableton: quella standard + quelle scritte nelle preferenze di Live."""
    trovate = []
    home = os.path.expanduser("~")
    for p in (os.path.join(home, "Documents", "Ableton", "User Library"),
              os.path.join(home, "Music", "Ableton", "User Library")):
        trovate.append(p)
    appdata = os.environ.get("APPDATA", "")
    for cfg in glob.glob(os.path.join(appdata, "Ableton", "Live *", "Preferences", "Library.cfg")):
        try:
            testo = open(cfg, encoding="utf-8", errors="ignore").read()
            blocco = re.search(r"<UserLibrary>(.*?)</UserLibrary>", testo, re.S)
            for m in re.finditer(r'<AbsolutePath Value="([^"]+)"', blocco.group(1) if blocco else ""):
                trovate.append(m.group(1))
        except Exception:
            pass
    uniche = []
    for p in trovate:
        if p and os.path.isdir(p) and os.path.normcase(p) not in [os.path.normcase(u) for u in uniche]:
            uniche.append(p)
    return uniche


def _cerca(cartella, schema, profondita=6):
    base = cartella.rstrip("\\/").count(os.sep)
    for radice, dirs, files in os.walk(cartella):
        if radice.count(os.sep) - base >= profondita:
            dirs[:] = []
        for f in files:
            if re.fullmatch(schema, f, re.I):
                return os.path.join(radice, f)
    return None


def magenta_installato():
    for ul in cartelle_user_library():
        if _cerca(ul, r"magenta.*\.amxd"):
            return True
    return False


def ha_max_for_live():
    """True se c'è Live Suite (Max for Live incluso). None se non si sa (Live Standard: può averlo come add-on)."""
    for base in (os.environ.get("ProgramData", r"C:\ProgramData"), os.environ.get("ProgramFiles", r"C:\Program Files")):
        if glob.glob(os.path.join(base, "Ableton", "Live * Suite*")):
            return True
    return None


def cartella_destinazione_magenta():
    """Dove conviene copiare il file .amxd perché compaia nel Browser."""
    libs = cartelle_user_library()
    ul = libs[0] if libs else os.path.join(os.path.expanduser("~"), "Documents", "Ableton", "User Library")
    return os.path.join(ul, "Presets", "MIDI Effects", "Max MIDI Effect")


CONTROLLI = {"magenta": magenta_installato}
