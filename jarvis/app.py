"""MPJ – assistente che ti guida in Ableton Live illuminando i tasti da cliccare."""
import os, sys, json, threading, traceback, time
from PySide6.QtCore import Qt, QTimer, Signal, QObject
from PySide6.QtGui import QFont, QIcon, QColor
from PySide6.QtWidgets import (QMessageBox, QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QListWidget, QListWidgetItem, QTabWidget, QTextBrowser, QLineEdit,
                               QCheckBox, QComboBox, QFrame, QSizePolicy)
import win32gui, win32process, os as _os

from . import requisiti
from . import uia, lessons, ai as ai_mod, ricette, glossario, claude_ai, gemini_ai, config, segnalazioni, licenza, i18n
from .i18n import T, L
BRAINS = ["gemini", "claude", "ollama"]
from .overlay import Overlay
from .mouse import MouseWatcher
from .voice import Voice

BASE = config.APP_DIR
SETTINGS = config.SETTINGS

STYLE = """
QWidget { background: #0c1020; color: #e8ecff; font-family: 'Segoe UI'; font-size: 10.5pt; }
QTabWidget::pane { border: 1px solid #1f2a4a; border-radius: 8px; }
QTabBar::tab { background: #141a33; padding: 7px 14px; border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 2px; }
QTabBar::tab:selected { background: #1d2750; color: #00e5ff; }
QPushButton { background: #18224a; border: 1px solid #2a3a7a; border-radius: 8px; padding: 7px 12px; }
QPushButton:hover { background: #22306a; border-color: #00e5ff; }
QPushButton#primary { background: #00b8d4; color: #001018; font-weight: bold; border: none; }
QPushButton#primary:hover { background: #00e5ff; }
QPushButton#danger { background: #3a1430; border-color: #ff40c8; }
QListWidget, QTextBrowser, QLineEdit, QComboBox { background: #10152b; border: 1px solid #22305e; border-radius: 8px; padding: 4px; }
QListWidget::item { padding: 8px; border-bottom: 1px solid #1a2246; }
QListWidget::item:selected { background: #1d2a5a; color: #00e5ff; }
QLabel#title { font-size: 15pt; font-weight: bold; color: #00e5ff; }
QLabel#status { color: #8892b8; font-size: 9pt; }
QFrame#card { background: #111833; border: 1px solid #00e5ff; border-radius: 10px; }
QLabel#steptitle { font-size: 12pt; font-weight: bold; }
QLabel#warn { color: #ffb347; }
"""


def load_settings():
    config.migra_vecchie_impostazioni()
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"voce": False, "modello": "qwen2.5:14b"}

def save_settings(s):
    try:
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


class Bridge(QObject):
    ai_done = Signal(object, object)   # (question, data or Exception)
    ai_avviso = Signal(str)            # messaggi dell'AI mentre lavora (es. "riprovo tra 20 secondi")
    models = Signal(object)
    stream = Signal(str)
    keytest = Signal(str)
    trascritto = Signal(object)
    stream_done = Signal(object)


class Jarvis(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        i18n.imposta(self.settings.get("lingua") or i18n.rileva())
        segnalazioni.init(self.settings)
        save_settings(self.settings)
        self.lic = licenza.Licenza(self.settings, save_settings)
        self.lic.ricontrolla()
        self.setWindowTitle(config.NOME_ESTESO)
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.setStyleSheet(STYLE)
        scr = QApplication.primaryScreen().availableGeometry()
        self.resize(420, min(640, scr.height() - 40))
        self.move(scr.right() - 420, scr.bottom() - 680)

        self.scanner = uia.Scanner()
        self.scanner.start()
        self.overlay = Overlay()
        self.overlay.show()
        self.mouse = MouseWatcher()
        self.voice = Voice()
        self.voice.enabled = self.settings.get("voce", False)
        self.ai = ai_mod.AI(self.settings.get("modello", "qwen2.5:14b"))
        self.bridge = Bridge()
        self.bridge.ai_done.connect(self.on_ai_done)
        self.bridge.ai_avviso.connect(lambda t: self.chat.append(f"<p style='color:#8892b8'><i>{t}</i></p>"))
        self.bridge.models.connect(self.on_models)
        self.bridge.stream.connect(self.on_stream)
        self.bridge.keytest.connect(self.on_keytest)
        self.bridge.trascritto.connect(self.on_trascritto)
        from .microfono import Microfono
        self.mic = Microfono(self)
        self.mic.finito.connect(self.on_audio)
        self.mic.errore.connect(self.on_mic_err)
        self.mic.livello.connect(lambda lv: self.b_mic.setText("⏹" if lv < 0.15 else "🔊"))
        self.bridge.stream_done.connect(self.on_stream_done)
        self.runner = None
        self.last_step_id = None
        self.pending_lesson = None
        self.my_pid = _os.getpid()

        self.build_ui()
        self.reload_lessons()

        self.fast = QTimer(self); self.fast.timeout.connect(self.mouse.poll); self.fast.start(15)
        self.tick_t = QTimer(self); self.tick_t.timeout.connect(self.tick); self.tick_t.start(90)
        self.top_t = QTimer(self); self.top_t.timeout.connect(self.overlay.keep_on_top); self.top_t.start(1500)
        threading.Thread(target=self.check_ai, daemon=True).start()
        QTimer.singleShot(1500, self.chiedi_consenso)
        self.dbg_t = QTimer(self); self.dbg_t.timeout.connect(self.debug_channel); self.dbg_t.start(700)

    # ---------- interfaccia ----------
    def build_ui(self):
        L = QVBoxLayout(self); L.setContentsMargins(12, 10, 12, 12); L.setSpacing(8)
        h = QHBoxLayout()
        t = QLabel(config.NOME); t.setObjectName("title")
        h.addWidget(t); h.addStretch()
        L.addLayout(h)
        self.status = QLabel(T("cerco_ableton")); self.status.setObjectName("status")
        L.addWidget(self.status)

        # scheda del passo in corso
        self.card = QFrame(); self.card.setObjectName("card")
        C = QVBoxLayout(self.card); C.setContentsMargins(12, 10, 12, 10)
        self.lbl_progress = QLabel(""); self.lbl_progress.setObjectName("status")
        self.lbl_step = QLabel(""); self.lbl_step.setObjectName("steptitle"); self.lbl_step.setWordWrap(True)
        self.lbl_explain = QLabel(""); self.lbl_explain.setWordWrap(True)
        self.lbl_warn = QLabel(""); self.lbl_warn.setObjectName("warn"); self.lbl_warn.setWordWrap(True)
        C.addWidget(self.lbl_progress); C.addWidget(self.lbl_step); C.addWidget(self.lbl_explain); C.addWidget(self.lbl_warn)
        B = QHBoxLayout()
        self.b_prev = QPushButton(T("indietro")); self.b_prev.clicked.connect(lambda: self.move_step(-1))
        self.b_rep = QPushButton(T("ripeti")); self.b_rep.clicked.connect(self.repeat_step)
        self.b_next = QPushButton(T("avanti")); self.b_next.setObjectName("primary"); self.b_next.clicked.connect(lambda: self.move_step(1))
        self.b_stop = QPushButton("✕"); self.b_stop.setObjectName("danger"); self.b_stop.setFixedWidth(40); self.b_stop.clicked.connect(self.stop_lesson)
        for b in (self.b_prev, self.b_rep, self.b_next, self.b_stop):
            B.addWidget(b)
        C.addLayout(B)
        self.card.hide()
        L.addWidget(self.card)

        self.tabs = QTabWidget()
        # Lezioni
        w = QWidget(); V = QVBoxLayout(w)
        self.lst = QListWidget(); self.lst.setWordWrap(True)
        self.lst.itemDoubleClicked.connect(lambda *_: self.start_selected())
        self.lbl_desc = QLabel(""); self.lbl_desc.setWordWrap(True); self.lbl_desc.setObjectName("status")
        self.lst.currentRowChanged.connect(self.show_desc)
        bs = QPushButton(T("inizia")); bs.setObjectName("primary"); bs.clicked.connect(self.start_selected)
        V.addWidget(self.lst, 1); V.addWidget(self.lbl_desc); V.addWidget(bs)
        self.tabs.addTab(w, T("tab_lezioni"))
        # Chiedi
        w = QWidget(); V = QVBoxLayout(w)
        self.chat = QTextBrowser(); self.chat.setOpenExternalLinks(False)
        self.chat.setHtml("<p style='color:#8892b8'>" + T("chat_intro") + "</p>")
        self.inp = QLineEdit(); self.inp.setPlaceholderText(T("placeholder_domanda"))
        self.inp.returnPressed.connect(self.ask)
        hb = QHBoxLayout()
        self.b_ask = QPushButton(T("chiedi")); self.b_ask.setObjectName("primary"); self.b_ask.clicked.connect(self.ask)
        self.b_guide = QPushButton(T("guidami")); self.b_guide.clicked.connect(self.start_pending); self.b_guide.hide()
        self.b_lesson = QPushButton(""); self.b_lesson.setObjectName("primary"); self.b_lesson.clicked.connect(self.start_suggested); self.b_lesson.hide()
        self.suggested = None
        self.b_mic = QPushButton("🎤"); self.b_mic.setFixedWidth(46); self.b_mic.setToolTip(T("parla_con"))
        self.b_mic.clicked.connect(self.toggle_mic)
        hb.addWidget(self.b_mic); hb.addWidget(self.inp, 1); hb.addWidget(self.b_ask)
        V.addWidget(self.chat, 1); V.addWidget(self.b_lesson); V.addWidget(self.b_guide); V.addLayout(hb)
        self.tabs.addTab(w, T("tab_chiedi"))
        # Impostazioni (in un'area scorrevole, così la finestra resta compatta)
        from PySide6.QtWidgets import QScrollArea
        w = QWidget(); V = QVBoxLayout(w)
        hl0 = QHBoxLayout(); hl0.addWidget(QLabel(T("lingua") + ":"))
        self.cmb_lang = QComboBox(); self.cmb_lang.addItems(list(i18n.LINGUE.values()))
        self.cmb_lang.setCurrentIndex(list(i18n.LINGUE).index(i18n.lingua()))
        self.cmb_lang.currentIndexChanged.connect(self.set_lingua)
        hl0.addWidget(self.cmb_lang, 1); V.addLayout(hl0)
        self.lbl_lang = QLabel(""); self.lbl_lang.setObjectName("status"); V.addWidget(self.lbl_lang)
        self.cb_voice = QCheckBox(T("voce_cb"))
        self.cb_voice.setChecked(self.voice.enabled); self.cb_voice.toggled.connect(self.set_voice)
        V.addWidget(self.cb_voice)
        V.addWidget(QLabel(T("licenza")))
        self.lbl_lic = QLabel(self.lic.descrizione()); self.lbl_lic.setWordWrap(True); V.addWidget(self.lbl_lic)
        hl = QHBoxLayout()
        self.lic_edit = QLineEdit(); self.lic_edit.setPlaceholderText(T("codice_licenza"))
        bl = QPushButton(T("attiva")); bl.clicked.connect(self.attiva_licenza)
        hl.addWidget(self.lic_edit, 1); hl.addWidget(bl); V.addLayout(hl)
        if licenza.BETA:
            self.lic_edit.hide(); bl.hide()
        V.addWidget(QLabel(T("cervello")))
        self.cmb_brain = QComboBox()
        self.cmb_brain.addItems([T("cervello_gemini"), T("cervello_claude"), T("cervello_ollama")])
        self.cmb_brain.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_brain.setMinimumContentsLength(18)
        self.cmb_brain.setCurrentIndex(BRAINS.index(self.settings.get("cervello", "ollama")) if self.settings.get("cervello", "ollama") in BRAINS else 2)
        V.addWidget(self.cmb_brain)
        self.cloud_box = QWidget(); CB = QVBoxLayout(self.cloud_box); CB.setContentsMargins(0, 0, 0, 0)
        self.key_edit = QLineEdit(); self.key_edit.setEchoMode(QLineEdit.Password)
        CB.addWidget(self.key_edit)
        self.cmb_cmodel = QComboBox(); self.cmb_cmodel.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon); self.cmb_cmodel.setMinimumContentsLength(18); CB.addWidget(self.cmb_cmodel)
        bk = QPushButton(T("salva_chiave")); bk.setObjectName("primary"); bk.clicked.connect(self.save_key); CB.addWidget(bk)
        self.lbl_key = QLabel(""); self.lbl_key.setWordWrap(True); self.lbl_key.setObjectName("status"); CB.addWidget(self.lbl_key)
        self.lbl_keyhelp = QLabel(""); self.lbl_keyhelp.setWordWrap(True); self.lbl_keyhelp.setOpenExternalLinks(True); CB.addWidget(self.lbl_keyhelp)
        V.addWidget(self.cloud_box)
        self.cmb_brain.currentIndexChanged.connect(self.set_brain)
        self.cmb_cmodel.currentTextChanged.connect(self.set_cloud_model)
        self.refresh_brain_ui()
        V.addWidget(QLabel(T("modello_locale")))
        self.cmb = QComboBox(); self.cmb.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon); self.cmb.setMinimumContentsLength(18); self.cmb.addItem(self.ai.model); self.cmb.currentTextChanged.connect(self.set_model)
        V.addWidget(self.cmb)
        V.addWidget(QLabel("<span style='color:#8892b8'>" + T("modello_locale_info") + "</span>"))
        self.cb_tel = QCheckBox(T("telemetria_cb"))
        self.cb_tel.setChecked(bool(self.settings.get("telemetria")))
        self.cb_tel.toggled.connect(self.set_telemetria)
        V.addWidget(self.cb_tel)
        bd = QPushButton(T("apri_dati")); bd.clicked.connect(self.apri_dati); V.addWidget(bd)
        br = QPushButton(T("ricarica")); br.clicked.connect(self.reload_lessons); V.addWidget(br)
        if i18n.lingua() not in ("it", "en", "de"):
            self.b_trad = QPushButton(T("traduci_lezioni")); self.b_trad.clicked.connect(self.traduci_lezioni); V.addWidget(self.b_trad)
        bf = QPushButton(T("porta_ableton")); bf.clicked.connect(uia.focus_ableton); V.addWidget(bf)
        V.addStretch()
        V.addWidget(QLabel(f"<span style='color:#8892b8'>{config.NOME_ESTESO} · {T('versione')} {config.VERSIONE}</span>"))
        sa = QScrollArea(); sa.setWidget(w); sa.setWidgetResizable(True); sa.setFrameShape(QFrame.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tabs.addTab(sa, T("tab_impostazioni"))
        L.addWidget(self.tabs, 1)

    def show_desc(self, row):
        if 0 <= row < len(self.lessons):
            d = self.lessons[row]
            extra = ("  " + T("richiede_" + d["requisito"])) if d.get("requisito") else ""
            self.lbl_desc.setText(f"{L(d.get('descrizione',''))}  ({T('n_passi', n=len(d.get('passi',[])))}){extra}")

    def reload_lessons(self):
        self.lessons = lessons.load_all()
        self.lst.clear()
        for d in self.lessons:
            lock = d.get("pro") and not self.lic.puo("lezioni_avanzate")
            it = QListWidgetItem(("🔒 " if lock else "") + d.get("titolo", "?") + ("  · Pro" if d.get("pro") and not licenza.BETA else ""))
            self.lst.addItem(it)
        if self.lessons:
            self.lst.setCurrentRow(0)

    def set_brain(self, i):
        self.settings["cervello"] = BRAINS[i]
        save_settings(self.settings)
        if BRAINS[i] == "ollama":
            threading.Thread(target=self.check_ai, daemon=True).start()
        self.refresh_brain_ui()

    def refresh_brain_ui(self):
        br = self.settings.get("cervello", "ollama")
        self.cloud_box.setVisible(br in ("gemini", "claude"))
        if br not in ("gemini", "claude"):
            return
        mods = gemini_ai.MODELLI if br == "gemini" else claude_ai.MODELLI
        self.cmb_cmodel.blockSignals(True)
        self.cmb_cmodel.clear(); self.cmb_cmodel.addItems(self.settings.get(br + "_modelli") or mods)
        self.cmb_cmodel.setCurrentText(self.settings.get(br + "_modello", (self.settings.get(br + "_modelli") or mods)[0]))
        self.cmb_cmodel.blockSignals(False)
        saved = bool(self.settings.get(br + "_key_enc"))
        if br == "gemini":
            self.key_edit.setPlaceholderText(T("chiave_salvata_ph") if saved else T("chiave_gemini_ph"))
            self.lbl_keyhelp.setText("<span style='color:#8892b8'>" + T("aiuto_gemini") + "</span>")
        else:
            self.key_edit.setPlaceholderText(T("chiave_salvata_ph") if saved else T("chiave_claude_ph"))
            self.lbl_keyhelp.setText("<span style='color:#8892b8'>" + T("aiuto_claude") + "</span>")
        self.lbl_key.setText(T("chiave_ok") if saved else "")

    def set_cloud_model(self, m):
        br = self.settings.get("cervello")
        if m and br in ("gemini", "claude"):
            self.settings[br + "_modello"] = m
            save_settings(self.settings)

    def cloud(self):
        """Il cervello online scelto (Gemini o Claude), se c'è una chiave valida."""
        if not self.lic.puo("ai_online"):
            return None
        br = self.settings.get("cervello")
        if br not in ("gemini", "claude") or not self.settings.get(br + "_key_enc"):
            return None
        enc = self.settings[br + "_key_enc"]
        cache = getattr(self, "_keycache", {})
        if enc not in cache:
            cache[enc] = claude_ai.decifra(enc); self._keycache = cache
        key = cache[enc]
        if not key:
            return None
        mods = gemini_ai.MODELLI if br == "gemini" else claude_ai.MODELLI
        model = self.settings.get(br + "_modello") or (self.settings.get(br + "_modelli") or mods)[0]
        cur = getattr(self, "_cloud", None)
        if cur is None or cur.key != key or cur.model != model or getattr(self, "_cloud_br", "") != br:
            self._cloud = gemini_ai.GeminiAI(key, model, self.settings.get("gemini_modelli")) if br == "gemini" \
                else claude_ai.ClaudeAI(key, model)
            self._cloud_br = br
        return self._cloud

    claude = cloud   # compatibilità

    def altro_cloud(self):
        """Il cervello online di riserva (Claude se si usa Gemini e viceversa), se c'è la sua chiave."""
        br = self.settings.get("cervello")
        altro = {"gemini": "claude", "claude": "gemini"}.get(br)
        if not altro or not self.settings.get(altro + "_key_enc") or not self.lic.puo("ai_online"):
            return None, None
        key = claude_ai.decifra(self.settings[altro + "_key_enc"])
        if not key:
            return None, None
        if altro == "gemini":
            mods = self.settings.get("gemini_modelli") or gemini_ai.MODELLI
            return "Gemini", gemini_ai.GeminiAI(key, self.settings.get("gemini_modello") or mods[0], mods)
        return "Claude", claude_ai.ClaudeAI(key, self.settings.get("claude_modello") or claude_ai.MODELLI[0])

    def save_key(self):
        br = self.settings.get("cervello")
        if br not in ("gemini", "claude"):
            return
        k = self.key_edit.text().strip()
        if k:
            self.settings[br + "_key_enc"] = claude_ai.cifra(k)
            self.key_edit.clear()
        save_settings(self.settings)
        self.lbl_key.setText(T("provo_chiave"))
        c = self.cloud()
        if not c:
            self.lbl_key.setText(T("incolla_chiave"))
            return
        def work():
            try:
                if br == "gemini":
                    mods = c.list_models()
                    if mods:
                        self.settings["gemini_modelli"] = mods
                        if self.settings.get("gemini_modello") not in mods:
                            self.settings["gemini_modello"] = mods[0]
                            c.model = mods[0]
                        save_settings(self.settings)
                c.test()
                msg = T("collegato_ok", nome=("Gemini" if br == "gemini" else "Claude"), modello=c.model)
            except Exception as e:
                msg = T("non_funziona", err=e)
            self.bridge.keytest.emit(msg)
        threading.Thread(target=work, daemon=True).start()

    # ---------- voce ----------
    def toggle_mic(self):
        if self.mic.attivo:
            self.mic.stop()
            return
        if not self.lic.puo("voce"):
            self.offri_pro(T("la_voce"))
            return
        if not self.settings.get("gemini_key_enc"):
            self.chat.append(f"<p style='color:#ffb347'>{T('serve_gemini_voce')}</p>")
            return
        if self.mic.start():
            self.b_mic.setStyleSheet("background:#ff40c8; color:#001018;")
            self.inp.setPlaceholderText(T("ascolto"))

    def mic_reset(self, testo=None):
        self.b_mic.setStyleSheet(""); self.b_mic.setText("🎤"); self.b_mic.setEnabled(True)
        self.inp.setPlaceholderText(testo or T("placeholder_domanda"))

    def on_mic_err(self, msg):
        self.mic_reset()
        self.chat.append(f"<p style='color:#ffb347'>{msg}</p>")

    def on_audio(self, wav):
        self.b_mic.setStyleSheet(""); self.b_mic.setText("…"); self.b_mic.setEnabled(False)
        self.inp.setPlaceholderText(T("trascrivo"))
        key = self._keycache.get(self.settings["gemini_key_enc"]) if getattr(self, "_keycache", None) and self.settings["gemini_key_enc"] in self._keycache else claude_ai.decifra(self.settings["gemini_key_enc"])
        model = self.settings.get("gemini_modello") or (self.settings.get("gemini_modelli") or gemini_ai.MODELLI)[0]
        def work():
            try:
                self.bridge.trascritto.emit(gemini_ai.transcribe(key, model, wav))
            except Exception as e:
                self.bridge.trascritto.emit(e)
        threading.Thread(target=work, daemon=True).start()

    def on_trascritto(self, res):
        self.mic_reset()
        if isinstance(res, Exception):
            self.chat.append(f"<p style='color:#ffb347'>{T('err_trascrizione', err=res)}</p>")
            return
        if not res:
            self.chat.append(f"<p style='color:#ffb347'>{T('nessuna_parola')}</p>")
            return
        self.tabs.setCurrentIndex(1)
        self.inp.setText(res)
        self.ask()

    def on_keytest(self, msg):
        if msg == "__trad_ok__":
            self.b_trad.setEnabled(True); self.b_trad.setText(T("traduzione_fatta"))
            self.reload_lessons()
            return
        self.refresh_brain_ui()
        self.lbl_key.setText(msg)

    def chiedi_consenso(self):
        if "telemetria" in self.settings:
            return
        box = QMessageBox(self)
        box.setWindowTitle(T("consenso_titolo"))
        box.setText(T("consenso_domanda"))
        box.setInformativeText(T("consenso_dettagli"))
        si = box.addButton(T("si_aiuto"), QMessageBox.YesRole)
        box.addButton(T("no_grazie"), QMessageBox.NoRole)
        box.exec()
        r = QMessageBox.Yes if box.clickedButton() is si else QMessageBox.No
        self.settings["telemetria"] = (r == QMessageBox.Yes)
        save_settings(self.settings)
        self.cb_tel.setChecked(self.settings["telemetria"])

    def attiva_licenza(self):
        ok, msg = self.lic.attiva(self.lic_edit.text())
        self.lbl_lic.setText(("✓ " if ok else "✗ ") + msg)
        if ok:
            self.lic_edit.clear()
            self.reload_lessons()
            segnalazioni.invia("licenza_attivata", tipo=self.lic.dati().get("tipo"))

    def traduci_lezioni(self):
        """Traduce le lezioni (dall'inglese) nella lingua scelta usando l'AI online, e le salva per le volte dopo."""
        c = self.cloud()
        if not c:
            self.offri_pro(T("traduci_lezioni"))
            return
        lang = i18n.lingua()
        self.b_trad.setEnabled(False); self.b_trad.setText(T("traduzione_in_corso"))
        def work():
            import glob
            dst = os.path.join(config.DATA_DIR, "lezioni_tradotte", lang)
            os.makedirs(dst, exist_ok=True)
            for f in sorted(glob.glob(os.path.join(lessons.DIR, "i18n", "en", "*.json"))):
                try:
                    src = open(f, encoding="utf-8").read()
                    out = c.testo(f"Translate all the text values of this JSON from English to {i18n.NOMI_IN_INGLESE[lang]}. "
                                  "It is a beginner lesson for Ableton Live. Keep keys, structure, numbers and symbols unchanged; "
                                  "keep Ableton product/device names (Drum Rack, Drift, Session View…) as Ableton shows them in that language. "
                                  "Reply ONLY with the JSON.\n\n" + src, json_out=True)
                    import re as _re
                    m = _re.search(r"\{.*\}", out, _re.S)
                    data = json.loads(m.group(0))
                    with open(os.path.join(dst, os.path.basename(f)), "w", encoding="utf-8") as fh:
                        json.dump(data, fh, ensure_ascii=False, indent=1)
                except Exception:
                    pass
            self.bridge.keytest.emit("__trad_ok__")
        threading.Thread(target=work, daemon=True).start()

    def set_lingua(self, i):
        self.settings["lingua"] = list(i18n.LINGUE)[i]
        save_settings(self.settings)
        self.lbl_lang.setText(T("lingua_riavvio"))

    def set_telemetria(self, on):
        self.settings["telemetria"] = bool(on)
        save_settings(self.settings)

    def apri_dati(self):
        os.startfile(config.DATA_DIR)

    def set_voice(self, on):
        self.voice.enabled = on
        self.settings["voce"] = on; save_settings(self.settings)
        if on:
            self.voice.say(T("ciao"))

    def set_model(self, m):
        if m:
            self.ai.model = m
            self.settings["modello"] = m; save_settings(self.settings)

    def check_ai(self):
        self.ai_status = T("ai_controllo")
        if self.settings.get("cervello") in ("gemini", "claude"):
            self.ai_status = T("ai_non_usata")
            return
        models = self.ai.available()
        if models is None:
            self.ai_status = T("ai_avvio")
            if ai_mod.start_ollama():
                models = self.ai.available()
        self.bridge.models.emit(models)

    def on_models(self, models):
        if models is None:
            self.ai_status = T("ai_non_parte")
            QTimer.singleShot(15000, lambda: threading.Thread(target=self.check_ai, daemon=True).start())
            return
        chat_models = [m for m in models if "bge" not in m and "embed" not in m]
        self.cmb.blockSignals(True)
        self.cmb.clear()
        self.cmb.addItems(chat_models)
        if self.ai.model not in chat_models and chat_models:
            pref = [m for m in chat_models if m.startswith("qwen2.5:14b")] or [m for m in chat_models if m.startswith("qwen2.5:7b")] or chat_models
            self.ai.model = pref[0]
        self.cmb.setCurrentText(self.ai.model)
        self.cmb.blockSignals(False)
        self.ai_status = T("ai_prepara", m=self.ai.model)
        def warm():
            ok = ai_mod.warmup(self.ai.model)
            self.ai_status = T("ai_pronta", m=self.ai.model) if ok else T("ai_non_risponde")
        threading.Thread(target=warm, daemon=True).start()

    # ---------- lezioni ----------
    def start_selected(self):
        r = self.lst.currentRow()
        if 0 <= r < len(self.lessons):
            self.start_lesson(self.lessons[r])

    def offri_pro(self, cosa):
        box = QMessageBox(self)
        box.setWindowTitle("MPJ Pro")
        box.setText(T("pro_titolo", cosa=cosa))
        box.setInformativeText(T("pro_dettagli"))
        bi = box.addButton(T("inserisci_codice"), QMessageBox.AcceptRole)
        bb = box.addButton(T("scopri_pro"), QMessageBox.ActionRole) if licenza.URL_ACQUISTO else None
        box.addButton(T("chiudi"), QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() is bi:
            self.show_full(); self.tabs.setCurrentIndex(2); self.lic_edit.setFocus()
        elif bb is not None and box.clickedButton() is bb:
            import webbrowser; webbrowser.open(licenza.URL_ACQUISTO)

    def controlla_requisito(self, lesson):
        """Se alla lezione serve un plugin non installato, spiega come averlo. True = si può partire."""
        req = lesson.get("requisito")
        chk = requisiti.CONTROLLI.get(req)
        try:
            if not chk or chk():
                return True
        except Exception:
            return True
        box = QMessageBox(self)
        box.setWindowTitle(config.NOME)
        box.setIcon(QMessageBox.Information)
        box.setText(T("manca_" + req))
        dett = T("installa_" + req, cartella=requisiti.cartella_destinazione_magenta())
        if requisiti.ha_max_for_live() is not True:
            dett += "\n\n" + T("serve_m4l")
        box.setInformativeText(dett)
        b_dl = box.addButton(T("scarica_gratis"), QMessageBox.AcceptRole)
        b_ok = box.addButton(T("gia_installato"), QMessageBox.ActionRole)
        box.addButton(T("chiudi"), QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() is b_dl:
            import webbrowser
            webbrowser.open(requisiti.URL_MAGENTA)
            try:
                dest = requisiti.cartella_destinazione_magenta()
                os.makedirs(dest, exist_ok=True)
                os.startfile(dest)
            except Exception:
                pass
            return False
        if box.clickedButton() is b_ok:
            return True
        segnalazioni.invia("requisito_mancante", req=req)
        return False

    def start_lesson(self, lesson):
        if not lesson.get("passi"):
            return
        if lesson.get("pro") and not self.lic.puo("lezioni_avanzate"):
            self.offri_pro(T("questa_lezione"))
            return
        if not self.controlla_requisito(lesson):
            return
        self.runner = lessons.Runner(lesson)
        self.runner.goto(0, self.scanner.get())
        self.last_step_id = None
        self.card.show()
        self.tabs.hide()
        self.compact()
        uia.focus_ableton()
        self.refresh_card()

    def stop_lesson(self):
        self.runner = None
        self.card.hide()
        self.overlay.clear()
        self.show_full()

    def compact(self):
        self.setMinimumHeight(0)
        def fit():
            self.resize(400, self.layout().sizeHint().height() + 10)
            self.dodge([])
        QTimer.singleShot(30, fit)

    def show_full(self):
        self.tabs.show()
        ag = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        self.resize(420, min(640, ag.height() - 40))
        self.dodge(None)

    def move_step(self, d):
        if self.runner and d > 0 and self.runner.step:
            st = self.runner.step
            if st.get("attendi") or st.get("azione", "click") != "guarda":
                segnalazioni.invia("passo_saltato", lezione=os.path.basename(self.runner.lesson.get("_file", "")) or "guida_ai",
                                   passo=self.runner.i, testo=st.get("testo", "")[:80] if self.runner.lesson.get("_file") else "")
        if self.runner:
            self.runner.goto(self.runner.i + d, self.scanner.get())
            self.after_step_change()

    def repeat_step(self):
        if self.runner:
            self.runner.goto(self.runner.i, self.scanner.get())
            self.last_step_id = None
            self.refresh_card()
            uia.focus_ableton()

    def after_step_change(self):
        if self.runner and self.runner.done:
            segnalazioni.invia("lezione_completata", lezione=os.path.basename(self.runner.lesson.get("_file", "")) or "guida_ai")
            self.lbl_progress.setText(L(self.runner.lesson.get("titolo", "")))
            fin = L(self.runner.lesson.get("fine")) or T("lezione_completata")
            self.lbl_step.setText("✓ " + fin)
            self.lbl_explain.setText("")
            self.lbl_warn.setText("")
            self.overlay.clear()
            self.voice.say(fin)
            self.runner = None
            QTimer.singleShot(6000, lambda: ((self.card.hide(), self.show_full()) if self.runner is None else None))
            return
        self.refresh_card()

    def refresh_card(self):
        r = self.runner
        if not r or r.done:
            return
        st = r.step
        sid = (id(r), r.i)
        self.lbl_progress.setText(f"{L(r.lesson.get('titolo',''))} · {T('passo_di', i=r.i+1, n=len(r.steps))}")
        self.lbl_step.setText(L(st.get("testo", "")))
        self.lbl_explain.setText(L(st.get("spiega", "")))
        if not self.tabs.isVisible():
            self.compact()
        manual = st.get("azione") == "guarda" and not st.get("attendi")
        self.b_next.setText(T("avanti") if manual else T("salta"))
        self.b_prev.setEnabled(r.i > 0)
        if sid != self.last_step_id:
            self.last_step_id = sid
            self.voice.say(L(st.get("voce")) or (L(st.get("testo", "")) + ". " + L(st.get("spiega", ""))))

    def dodge(self, rects):
        """Sposta il pannello in un angolo libero se copre il tasto da cliccare."""
        scr = self.screen() or QApplication.primaryScreen()
        ag = scr.availableGeometry(); dpr = scr.devicePixelRatio()
        mx = self.settings.get("demo_max_x") if config.DEBUG else None   # solo per registrare demo
        if mx:
            ag.setRight(min(ag.right(), int(mx)))
        w, h = self.frameGeometry().width(), self.frameGeometry().height()
        m = 12
        h = min(h, ag.height() - 2 * m)
        top = min(ag.top() + m + 90, ag.bottom() - h - m)
        corners = [(ag.right() - w - m, max(ag.top() + m, ag.bottom() - h - m)), (ag.right() - w - m, max(ag.top() + m, top)),
                   (ag.left() + m, max(ag.top() + m, ag.bottom() - h - m)), (ag.left() + m, max(ag.top() + m, top))]
        def hits(x, y):
            if not rects:
                return False
            for r in rects:
                if not r:
                    continue
                l, t, rr, b = [v / dpr for v in r]
                if not (rr + 20 < x or l - 20 > x + w or b + 20 < y or t - 20 > y + h):
                    return True
            return False
        cur = self.frameGeometry()
        if rects is None:
            self.move(*corners[0]); return
        inside = ag.contains(cur.topLeft()) and ag.contains(cur.bottomRight())
        if inside and not hits(cur.x(), cur.y()):
            return
        for x, y in corners:
            if not hits(x, y):
                self.move(x, y)
                return

    def tick(self):
        snap = self.scanner.get()
        if snap is None:
            self.status.setText(T("ableton_non_trovato") + " · " + getattr(self, "ai_status", ""))
        else:
            if not self.settings.get("_ableton"):
                try:
                    h = uia.main_window()
                    t = win32gui.GetWindowText(h) if h else ""
                    self.settings["_ableton"] = t.split(" - ")[-1] if " - " in t else t
                except Exception:
                    pass
            c = self.cloud()
            ai_s = (f"AI: {'Gemini' if self.settings.get('cervello') == 'gemini' else 'Claude'} ({c.model})" if c else getattr(self, "ai_status", ""))
            self.status.setText(T("ableton_collegato") + " · " + ai_s)
        events = self.mouse.take()
        if events:
            self.last_events = (getattr(self, "last_events", []) + events)[-6:]
        r = self.runner
        if not r or r.done:
            self.overlay.clear()
            return
        if r.check(snap, events):
            r.goto(r.i + 1, snap)
            self.after_step_change()
            return
        st = r.step
        t1, t2 = r.targets(snap)
        hint = lessons.requirement_hint(lessons.infer_req(st), snap)
        fg = win32gui.GetForegroundWindow()
        try:
            _, fpid = win32process.GetWindowThreadProcessId(fg)
        except Exception:
            fpid = 0
        show = snap is not None and not snap.minimized and (snap.foreground or fpid == self.my_pid)
        if not show and snap is not None and not snap.minimized and fg:
            # davanti c'è un'altra finestra: se non copre il tasto da illuminare, l'illuminazione si mostra lo stesso
            try:
                import ctypes
                ab = set(uia.ableton_windows())
                rr = [x.rect for x in (t1, t2) if x] + ([hint[0]] if hint and hint[0] else [])
                def scoperto(r):
                    hw = win32gui.WindowFromPoint(((r[0] + r[2]) // 2, (r[1] + r[3]) // 2))
                    root = ctypes.windll.user32.GetAncestor(hw, 2) or hw       # GA_ROOT
                    if root in ab:
                        return True
                    _, pid = win32process.GetWindowThreadProcessId(root)
                    return pid == self.my_pid
                show = bool(rr) and all(scoperto(r) for r in rr)
            except Exception:
                pass
        if hint and show:
            rect, bubble, warn = hint
            if rect:
                self.overlay.set_target(rect, bubble, "look")
                self.dodge([rect])
            else:
                self.overlay.clear()
            self.lbl_warn.setText(warn)
        elif t1 and show:
            mode = st.get("azione", "click")
            label = L(st.get("bolla")) or L(st.get("testo", ""))
            if r.used_spec and r.used_spec.get("bolla"):
                label = r.used_spec["bolla"]
            if t1.ctype == 50011:
                mode = "menu"
            elif t1.lct == "zona" and mode != "drag":
                mode = "sopra"
            if mode == "drag" and t2:
                self.overlay.set_target(t1.rect, label, mode, t2.rect)
            else:
                self.overlay.set_target(t1.rect, label, mode)
            self.dodge([t1.rect, t2.rect if t2 else None])
            self.lbl_warn.setText("")
        else:
            self.overlay.clear()
            if snap is None:
                self.lbl_warn.setText(T("apri_ableton"))
            elif snap.minimized or not show:
                self.lbl_warn.setText(T("porta_avanti"))
            elif st.get("target") and "ContentBrowser" in json.dumps(st.get("target")) and \
                    snap.find({"aid_contains": "SearchIndication.ClearFiltersButton"}):
                b = snap.find({"aid_contains": "SearchIndication.ClearFiltersButton"})
                self.overlay.set_target(b.rect, T("ricerca_bolla"), "click")
                self.lbl_warn.setText(T("ricerca_attiva"))
            elif st.get("target"):
                self._nf = getattr(self, "_nf", {})
                k = (id(r), r.i)
                self._nf.setdefault(k, time.time())
                if time.time() - self._nf[k] > 8 and r.lesson.get("_file"):
                    segnalazioni.invia("tasto_non_trovato", lezione=os.path.basename(r.lesson["_file"]), passo=r.i,
                                       target=json.dumps(st.get("target"), ensure_ascii=False)[:300])
                self.lbl_warn.setText(L(st.get("se_non_vedo")) or T("non_vedo"))
            else:
                self.lbl_warn.setText("")

    # ---------- AI ----------
    def ask(self):
        q = self.inp.text().strip()
        if not q:
            return
        self.inp.clear()
        self.chat.append(f"<p><b style='color:#00e5ff'>{T('tu')}:</b> {q}</p>")
        self.b_ask.setEnabled(False); self.b_guide.hide(); self.b_lesson.hide()
        ql = q.lower()
        best, score = None, 0
        for d in self.lessons:
            sc = sum(1 for w in d.get("parole", []) if w in ql)
            if sc > score:
                best, score = d, sc
        if best:
            self.suggested = best
            self.b_lesson.setText(T("lezione_pronta", t=L(best.get("titolo", ""))))
            self.b_lesson.show()
        # con un cervello online (Gemini/Claude) va tutto a lui: vede lo schermo e capisce la domanda intera.
        # Le ricette e il glossario restano per l'AI locale, che da sola sbaglierebbe.
        cloud_on = self.cloud() is not None or i18n.lingua() != "it"
        self.recipe = None if cloud_on else ricette.ricetta(q)
        if self.recipe:
            self.pending_lesson = self.recipe
            ans = self.recipe.get("risposta") or T("ti_illumino")
            items = "".join(f"<li>{p['testo']}</li>" for p in self.recipe["passi"])
            self.chat.append(f"<p><b style='color:#ff40c8'>MPJ:</b> {ans}</p><ol>{items}</ol>")
            self.b_guide.show()
            self.voice.say(ans)
            self.b_ask.setEnabled(True)
            return
        g = None if cloud_on else glossario.cerca(q)
        if g:
            self.chat.append(f"<p><b style='color:#ff40c8'>MPJ:</b> {g}</p>")
            self.voice.say(g)
            self.b_ask.setEnabled(True)
            return
        snap = self.scanner.get()
        summary = snap.summary() if snap else []
        self.ask_snap = snap
        c = self.claude()
        if c:
            nome = "Gemini" if self.settings.get("cervello") == "gemini" else "Claude"
            self.chat.append(f"<p style='color:#8892b8'><i>{T('sta_guardando', nome=nome)}</i></p>")
            nome_r, riserva = self.altro_cloud()
            if hasattr(c, "avviso"):
                c.avviso = self.bridge.ai_avviso.emit
            def work_c():
                try:
                    data = c.ask(q, summary)
                except Exception as e:
                    data = e
                    if riserva is not None:          # Gemini pieno? provo con l'altro cervello
                        try:
                            data = riserva.ask(q, summary)
                            data["_riserva"] = nome_r
                        except Exception as e2:
                            data = e
                self.bridge.ai_done.emit(q, data)
            threading.Thread(target=work_c, daemon=True).start()
            return
        self.chat_base = self.chat.toHtml()
        self.on_stream(f"<i style='color:#8892b8'>{T('sto_pensando')}</i>")
        def work():
            if self.ai.available() is None:
                ai_mod.start_ollama()
            try:
                txt = ai_mod.ask_stream(self.ai, q, lambda t: self.bridge.stream.emit(t))
                self.bridge.stream_done.emit(txt)
            except Exception as e:
                self.bridge.stream_done.emit(e)
        threading.Thread(target=work, daemon=True).start()

    def on_stream(self, text):
        import html as _h
        body = text if text.startswith("<i") else _h.escape(text).replace("\n", "<br>")
        self.chat.setHtml(self.chat_base + f"<p><b style='color:#ff40c8'>MPJ:</b> {body}</p>")
        sb = self.chat.verticalScrollBar(); sb.setValue(sb.maximum())

    def on_stream_done(self, res):
        self.b_ask.setEnabled(True)
        if isinstance(res, Exception):
            self.chat.setHtml(self.chat_base + f"<p style='color:#ffb347'>{T('ollama_giu')}<br><small>({type(res).__name__})</small></p>")
            return
        self.voice.say(res)

    def on_ai_done(self, q, data):
        self.b_ask.setEnabled(True)
        if isinstance(data, Exception):
            segnalazioni.invia("errore_ai", cervello=self.settings.get("cervello"), messaggio=str(data)[:200])
            s = str(data).lower()
            if "quota_giorno" in s:
                self.chat.append(f"<p style='color:#ffb347'>{T('ai_quota_giorno')}</p>")
            elif any(k in s for k in ("demand", "overload", "unavailable", "quota", "rate", "exhausted", "timeout", "busy")):
                self.chat.append(f"<p style='color:#ffb347'>{T('ai_occupata')}</p>")
            else:
                self.chat.append(f"<p style='color:#ffb347'>{T('ai_errore', err=data)}</p>")
            return
        if data.get("_riserva"):
            self.chat.append(f"<p style='color:#8892b8'><i>{T('ai_riserva', nome=data['_riserva'])}</i></p>")
        ans = (data.get("risposta") or "").replace("\n", "<br>")
        self.chat.append(f"<p><b style='color:#ff40c8'>MPJ:</b> {ans}</p>")
        lesson = ai_mod.steps_to_lesson(q, data, getattr(self, "ask_snap", None) or self.scanner.get())
        if getattr(self, "recipe", None):
            lesson = {"passi": []}     # la ricetta affidabile ha la precedenza sui passi dell'AI
        if lesson["passi"]:
            items = "".join(f"<li>{p['testo']}{' ✨' if p.get('target') else ''}</li>" for p in lesson["passi"])
            self.chat.append(f"<ol>{items}</ol>")
            self.pending_lesson = lesson
            self.b_guide.show()
        self.voice.say(data.get("risposta", ""))

    def start_suggested(self):
        if self.suggested:
            self.start_lesson(self.suggested)

    def start_pending(self):
        if self.pending_lesson:
            self.start_lesson(self.pending_lesson)

    # ---------- canale di test (usato solo per collaudo) ----------
    def debug_channel(self):
        if not config.DEBUG:
            return
        d = config.TOOLS_DIR
        cmdf = os.path.join(d, "cmd.json")
        try:
            snap = self.scanner.get()
            st = {"lezione": self.runner.lesson.get("titolo") if self.runner else None,
                  "passo": self.runner.i if self.runner else None,
                  "testo": self.lbl_step.text(), "avviso": self.lbl_warn.text(),
                  "overlay": self.overlay.target, "overlay2": self.overlay.target2,
                  "bolla": self.overlay.label, "ableton": snap is not None,
                  "fg": snap.foreground if snap else None, "n": len(snap.elems) if snap else 0,
                  "status": self.status.text(), "t": time.time(),
                  "clic": getattr(self, "last_events", [])}
            with open(os.path.join(d, "stato.json"), "w", encoding="utf-8") as f:
                json.dump(st, f, ensure_ascii=False, indent=1)
        except Exception as e:
            pass
        if not os.path.exists(cmdf):
            return
        try:
            with open(cmdf, encoding="utf-8") as f:
                cmd = json.load(f)
            os.remove(cmdf)
        except Exception:
            return
        a = cmd.get("azione")
        try:
            if a == "screenshot":
                import mss, mss.tools
                with mss.mss() as m:
                    img = m.grab(m.monitors[0])
                    mss.tools.to_png(img.rgb, img.size, output=os.path.join(d, "screen.png"))
            elif a == "lezione":
                self.reload_lessons()
                self.start_lesson(self.lessons[int(cmd["indice"])])
            elif a == "passo" and self.runner:
                self.runner.goto(int(cmd["i"]), self.scanner.get()); self.after_step_change()
            elif a == "chiedi":
                self.tabs.setCurrentIndex(1); self.inp.setText(cmd["testo"]); self.ask()
            elif a == "guida":
                self.start_pending()
            elif a == "stop":
                self.stop_lesson()
            elif a == "modello":
                self.cmb.setCurrentText(cmd["nome"]); self.set_model(cmd["nome"])
            elif a == "registra":
                threading.Thread(target=registra_schermo, args=(os.path.join(d, cmd.get("file", "demo.mp4")),
                                 float(cmd.get("secondi", 120)), int(cmd.get("fps", 15))), daemon=True).start()
            elif a == "esci":
                self.close()
            elif a == "chat":
                with open(os.path.join(d, "chat.html"), "w", encoding="utf-8") as f:
                    f.write(self.chat.toPlainText())
        except Exception:
            with open(os.path.join(d, "cmd_err.txt"), "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())

    def closeEvent(self, ev):
        self.scanner.stop()
        self.overlay.close()
        super().closeEvent(ev)


def registra_schermo(percorso, secondi, fps):
    """Solo per collaudo/demo: registra il monitor principale (con il puntatore disegnato) in un MP4."""
    import mss, cv2, numpy as np, ctypes
    from ctypes import wintypes
    stop = percorso + ".stop"
    with mss.mss() as m:
        mon = m.monitors[1]
        w, h = mon["width"], mon["height"]
        vw = cv2.VideoWriter(percorso, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        t0 = time.time(); n = 0
        pt = wintypes.POINT()
        while time.time() - t0 < secondi and not os.path.exists(stop):
            fr = np.array(m.grab(mon))[:, :, :3].copy()
            ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
            x, y = pt.x - mon["left"], pt.y - mon["top"]
            pts = np.array([[x, y], [x, y + 22], [x + 6, y + 17], [x + 11, y + 27], [x + 15, y + 25], [x + 10, y + 15], [x + 17, y + 15]], np.int32)
            cv2.fillPoly(fr, [pts], (255, 255, 255)); cv2.polylines(fr, [pts], True, (0, 0, 0), 1, cv2.LINE_AA)
            n += 1
            while time.time() - t0 < n / fps:
                time.sleep(0.002)
            vw.write(fr)
        vw.release()
    with open(percorso + ".fatto", "w") as f:
        f.write(str(n))


def icona():
    from PySide6.QtGui import QPixmap, QPainter, QLinearGradient, QBrush, QPen
    pm = QPixmap(256, 256); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
    g = QLinearGradient(0, 0, 256, 256); g.setColorAt(0, QColor(0, 229, 255)); g.setColorAt(1, QColor(255, 64, 200))
    p.setBrush(QBrush(g)); p.setPen(Qt.NoPen); p.drawRoundedRect(8, 8, 240, 240, 56, 56)
    p.setBrush(QColor(12, 16, 32)); p.drawRoundedRect(24, 24, 208, 208, 44, 44)
    f = QFont("Segoe UI", 64); f.setBold(True); p.setFont(f); p.setPen(QColor(0, 229, 255))
    p.drawText(pm.rect(), Qt.AlignCenter, "MPJ"); p.end()
    return QIcon(pm), pm


def main():
    app = QApplication(sys.argv)
    ic, pm = icona()
    app.setWindowIcon(ic)
    if len(sys.argv) > 2 and sys.argv[1] == "--salva-icona":
        pm.save(sys.argv[2]); return
    app.setApplicationName(config.NOME)
    w = Jarvis()
    w.setMaximumWidth(520)
    w.show()
    def visibile():
        # chi avvia MPJ "nascosto" (es. da uno script) può farlo partire ridotto a icona: lo riporto sempre visibile
        try:
            h = int(w.winId())
            if win32gui.IsIconic(h) or not win32gui.IsWindowVisible(h):
                win32gui.ShowWindow(h, 9)          # SW_RESTORE
        except Exception:
            pass
        w.showNormal(); w.raise_(); w.activateWindow()
        w.dodge(None)
    QTimer.singleShot(200, visibile)
    QTimer.singleShot(1500, visibile)
    sys.exit(app.exec())


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(config.ERRORI, "a", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
