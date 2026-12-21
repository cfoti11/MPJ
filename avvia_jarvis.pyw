# Vecchio nome del file di avvio: ora avvia MPJ (mpj.py).
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv[0] = os.path.join(HERE, "mpj.py")
runpy.run_path(os.path.join(HERE, "mpj.py"), run_name="__main__")
