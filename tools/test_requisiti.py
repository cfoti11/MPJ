import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jarvis import requisiti
out = []
out.append("librerie: %r" % requisiti.cartelle_user_library())
out.append("magenta: %r" % requisiti.magenta_installato())
out.append("m4l: %r" % requisiti.ha_max_for_live())
out.append("dest: %r" % requisiti.cartella_destinazione_magenta())
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_requisiti_log.txt"), "w", encoding="utf-8").write("\n".join(out))
