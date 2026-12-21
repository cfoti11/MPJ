"""Punto di avvio di MPJ (usato anche per creare il file .exe)."""
import os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
if not getattr(sys, "frozen", False) and os.path.exists(os.path.join(HERE, "tools", "debug.flag")):
    try:
        with open(os.path.join(HERE, "tools", "avvio_debug.txt"), "a", encoding="utf-8") as _f:
            _f.write(f"{time.strftime('%H:%M:%S')} exe={sys.executable} prefix={sys.prefix} argv={sys.argv}\n")
    except Exception:
        pass
# dalla cartella del progetto: se aperto con un altro Python, si riavvia con quello di MPJ (venv)
if not getattr(sys, "frozen", False):
    vpy = os.path.join(HERE, "venv", "Scripts", "pythonw.exe")
    if os.path.normcase(os.path.abspath(sys.prefix)) != os.path.normcase(os.path.join(HERE, "venv")) and os.path.exists(vpy):
        import subprocess
        subprocess.Popen([vpy, os.path.abspath(__file__)] + sys.argv[1:], cwd=HERE)
        sys.exit(0)
sys.path.insert(0, HERE)
try:
    import win32gui, win32con, win32process, win32api
    TITOLI = ("JARVIS · Musica", "MPJ · Music Production Journey", "MPJ")
    def chiudi_vecchie():
        """Una sola copia alla volta: chiude le altre finestre di MPJ (e, se non rispondono, il loro processo)."""
        pids = set()
        def _cb(h, _):
            if win32gui.GetWindowText(h) in TITOLI:
                _, pid = win32process.GetWindowThreadProcessId(h)
                if pid != os.getpid():
                    pids.add(pid)
                    win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
        win32gui.EnumWindows(_cb, None)
        if not pids:
            return
        time.sleep(1.2)
        for pid in pids:
            try:
                hp = win32api.OpenProcess(win32con.PROCESS_TERMINATE | win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
                if win32process.GetExitCodeProcess(hp) == 259:      # ancora vivo
                    win32api.TerminateProcess(hp, 0)
                win32api.CloseHandle(hp)
            except Exception:
                pass
    if "--salva-icona" not in sys.argv:
        chiudi_vecchie()
    from jarvis.app import main
    main()
except Exception:
    d = os.path.join(os.environ.get("APPDATA", HERE), "MPJ"); os.makedirs(d, exist_ok=True)
    for dd in ([d] + ([HERE] if not getattr(sys, "frozen", False) else [])):
        try:
            with open(os.path.join(dd, "errore.txt"), "a", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        except Exception:
            pass
