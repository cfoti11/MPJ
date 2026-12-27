import json, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lezioni")
KW = {'00_tour.json': ['interfaccia', 'schermo', 'zone', 'dove si trova', 'come funziona ableton', 'iniziare', 'principiante'], '01_primo_beat.json': ['batteria', 'beat', 'drum', 'ritmo', 'cassa', 'kick', 'rullante', 'charleston', 'hihat', 'drum rack'], '02_synth_drift.json': ['synth', 'sintetizzatore', 'basso', 'bassline', 'melodia', 'drift', 'tastiera', 'suonare', 'note'], '03_magenta.json': ['magenta', 'intelligenza artificiale', 'plugin ai', "l'ai", 'genera', 'generare', 'generate', 'drumify'], '04_effetti.json': ['effetto', 'effetti', 'riverbero', 'reverb', 'filtro', 'auto filter', 'delay', 'mandata', 'send'], '05_mixer.json': ['mixer', 'volume', 'pan', 'solo', 'mute', 'bilanciare', 'livelli'], '06_arrangiamento.json': ['arrangiamento', 'brano completo', 'struttura', 'automazione', 'timeline', 'linea del tempo'], '07_salva_esporta.json': ['salvare', 'salva', 'esportare', 'esporta', 'wav', 'mp3', 'bounce']}
def save(name, d):
    d["parole"] = KW.get(name, [])
    d["pro"] = name not in ("00_tour.json", "01_primo_beat.json", "02_synth_drift.json")
    if name == "00_tour.json":
        for st in d["passi"]:
            if st.get("target_alt"): st["richiede"] = "nessuna"
    with open(os.path.join(D, name), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

MENUBAR = {"File": 0, "Modifica": 1, "Crea": 2, "Riproduzione": 3, "Visualizza": 4, "Naviga": 5, "Opzioni": 6, "Aiuto": 7}
MENU = lambda n: {"menubar": MENUBAR[n]}
CMD = {"^Nuovo Live Set": "706", "^Salva Live Set come": "718", "^Esporta Audio/Video": "724"}
POS = {"^Nuovo Live Set": 0, "^Salva Live Set come": 9, "^Esporta Audio/Video": 14}
MENU_RE = lambda r: {"aid": CMD[r], "ct": 50011, "menu_pos": POS[r]}
SLOT = lambda t, s: {"aid": f"SessionView.Track[{t}].Slot[{s}]"}
TITLE = lambda t: {"aid": f"SessionView.Track[{t}].TitleBar"}
LAUNCH = lambda t, s: {"dentro": SLOT(t, s), "box": [0, 0, 18, 17], "base": [93, 17]}
SEARCH = {"aid": "ContentBrowser.KeywordEditorSplitter.BrowserToolbar.SearchField"}
DEV = lambda txt: {"aid_re": r"TrackView(\.Device\[\d+\])+", "name_contains": txt}
RESULT = lambda txt: {"ct": 50029, "name_contains": txt, "in_aid": "ContentBrowser"}
CLEAN = {"tutti": [{"esiste": {"aid": "SessionView.Track[0].TitleBar", "name_re": "^1-MIDI"}},
                   {"esiste": {"aid": "SessionView.Track[1].TitleBar", "name_re": "^2-MIDI"}},
                   {"non_esiste": {"aid": "SessionView.Track[0].Slot[0]", "name_contains": "Clip"}}]}
NOTE_EDITOR = {"aid": "ClipDetailView.MidiEditorSplitter.NoteEditorView.KeyTrackRackView"}

nuovo_set = [
 {"testo": "Apri il menu File", "bolla": "Clicca su File",
  "spiega": "Partiamo da un progetto pulito, così sai sempre dove sono le cose.",
  "target": MENU("File"), "azione": "click", "salta_se": CLEAN},
 {"testo": "Clicca «Nuovo Live Set»", "bolla": "Nuovo Live Set",
  "spiega": "Se Ableton chiede di salvare il progetto vecchio, scegli «No» (oppure «Sì» se ti serve).",
  "target": MENU_RE("^Nuovo Live Set"), "azione": "click", "attendi": CLEAN, "salta_se": CLEAN,
  "target_alt": [{"name_any": ["No", "Nein", "Non"], "ct": 50000, "bolla": "Clicca «No» per non salvare (oppure «Sì» se ti serve)"}],
  "se_non_vedo": "Apri prima il menu File in alto a sinistra."},
]

# 0 ---------------------------------------------------------------
save("00_tour.json", {
 "titolo": "1 · Conosci Ableton in 2 minuti",
 "descrizione": "Un giro guidato dello schermo: cosa fa ogni zona. Non devi creare niente, solo guardare e premere Avanti.",
 "passi": [
  {"testo": "Questa è la barra di Trasporto", "spiega": "Qui controlli il tempo del brano, avvii e fermi la musica, registri.", "target": {"aid": "Transport"}, "azione": "guarda"},
  {"testo": "Tempo (BPM)", "spiega": "La velocità del brano in battiti al minuto. House/minimal di solito 120–126. Si cambia trascinando su/giù col mouse o con doppio clic e scrivendo il numero.", "target": {"aid": "Transport.Tempo"}, "azione": "guarda"},
  {"testo": "Metronomo", "spiega": "Accende il «tic tac» che segna i battiti: utile quando suoni o registri.", "target": {"aid": "Transport.Metronome"}, "azione": "guarda"},
  {"testo": "Play e Stop", "spiega": "Avviano e fermano tutto. Scorciatoia: la barra spaziatrice.", "target": {"aid": "Transport.Play"}, "azione": "guarda"},
  {"testo": "Il Browser", "spiega": "È il tuo magazzino: suoni, batterie, strumenti, effetti, plugin e campioni. Da qui trascini le cose nelle tracce.", "target": {"aid": "ContentBrowser"}, "azione": "guarda"},
  {"testo": "Le categorie del Browser", "spiega": "Drums = batterie · Strumenti = synth e campionatori · Effetti Audio = riverbero, delay, filtri… · Plug-in = i plugin esterni (VST).", "target": {"sidebar": "albero"}, "azione": "guarda"},
  {"testo": "La Vista Sessione", "spiega": "Ogni colonna è una traccia. Le caselle (slot) contengono le clip: pezzi di musica che girano in loop. È il posto dove si provano le idee.", "target": {"aid": "SessionView"}, "target_alt": [{"aid": "ArrangementView"}], "azione": "guarda"},
  {"testo": "Uno slot", "spiega": "Doppio clic su uno slot vuoto di una traccia MIDI = nuova clip dove scrivere note.", "target": SLOT(0, 0), "azione": "guarda"},
  {"testo": "Il mixer della traccia", "spiega": "Volume, pan (destra/sinistra), mandate agli effetti, e i tasti: numero = accendi/spegni, S = solo, cerchio = arma registrazione.", "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer", "pick": 0}, "azione": "guarda"},
  {"testo": "La Vista Dettaglio", "spiega": "In basso vedi gli strumenti ed effetti della traccia selezionata, oppure le note della clip. Shift+Tab passa dall'una all'altra.", "target": {"aid": "TrackView"}, "target_alt": [{"aid": "ClipDetailView"}], "azione": "guarda"},
  {"testo": "La Finestra Info (in basso a sinistra)", "spiega": "Trucco d'oro: passa il mouse sopra qualsiasi cosa e lì Ableton ti spiega cos'è.", "target": {"dentro": {"aid": "ContentBrowser"}, "box": [0, 1.02, 1, 1.45], "base": [1, 1]}, "azione": "guarda"},
  {"testo": "Tastiera MIDI del computer", "spiega": "Accesa, puoi suonare gli strumenti con la tastiera del PC (A S D F G H J K). Tasto rapido: M.", "target": {"aid": "Transport.ComputerMidiKeyboard"}, "azione": "guarda"},
 ],
 "fine": "Giro completato! Ora conosci le zone principali. Prova la lezione 2 per fare il tuo primo beat."})

# 1 ---------------------------------------------------------------
save("01_primo_beat.json", {
 "titolo": "2 · Il tuo primo beat (Drum Rack)",
 "descrizione": "Carichi una batteria, crei una clip e disegni cassa, rullante e charleston. Alla fine il beat suona in loop.",
 "passi": nuovo_set + [
  {"testo": "Apri la categoria Drums", "bolla": "Clicca Drums",
   "spiega": "Qui ci sono i kit di batteria pronti.", "target": {"sidebar": 2}, "azione": "click"},
  {"testo": "Trascina un kit sulla traccia 1-MIDI", "bolla": "Trascina questo kit sulla traccia 1 (o doppio clic)",
   "spiega": "Tieni premuto il mouse sul kit e trascinalo sul nome della traccia 1-MIDI. Puoi anche fare doppio clic sul kit: si carica sulla traccia selezionata. Clicca una volta su un kit per ascoltarne l'anteprima.",
   "target": {"name_re": r"Kit\.adg$", "ct": 50029, "in_aid": "ContentBrowser"}, "target2": TITLE(0), "azione": "drag",
   "attendi": {"esiste": DEV("Drum Rack")},
   "se_non_vedo": "Apri la categoria Drums nel Browser a sinistra."},
  {"testo": "Ascolta i suoni del kit", "spiega": "Questo è il Drum Rack: ogni quadratino (pad) è un suono. Clicca i pad per sentirli: Kick = cassa, Snare = rullante, Clap = battito di mani, Hihat = charleston.",
   "target": DEV("Drum Rack"), "azione": "guarda"},
  {"testo": "Doppio clic sul primo slot della traccia 1", "bolla": "Doppio clic qui: nuova clip",
   "spiega": "Crei una clip MIDI vuota di 1 battuta, dove scrivere il ritmo.",
   "target": SLOT(0, 0), "azione": "double",
   "attendi": {"nome_contiene": [SLOT(0, 0), "Clip"]}},
  {"testo": "Attiva la Modalità Disegno", "bolla": "Clicca la matita (tasto B)",
   "spiega": "Con la matita ogni clic nella griglia aggiunge una nota; cliccando su una nota esistente la togli.",
   "target": {"aid": "Transport.DrawMode"}, "azione": "click",
   "attendi": {"attivo": {"aid": "Transport.DrawMode"}}, "salta_se": {"attivo": {"aid": "Transport.DrawMode"}}},
  {"testo": "Disegna la cassa sui 4 tempi", "bolla": "Nella riga «Kick» clicca sui 4 tempi",
   "spiega": "Trova la riga che si chiama Kick (cassa): se non la vedi, scorri con la rotellina del mouse sopra i nomi a sinistra. Se l'editor è piccolo, trascina in su la linea che lo separa dalla parte di sopra. Clicca sulla prima casella di ogni tempo: 1, 1.2, 1.3, 1.4 (le linee verticali più marcate). È il classico «four on the floor» della house. Poi premi Avanti.",
   "target": NOTE_EDITOR, "azione": "guarda"},
  {"testo": "Aggiungi rullante o clap sul 2 e sul 4", "bolla": "Riga Snare/Clap: tempi 2 e 4",
   "spiega": "Nella riga Snare (o Clap) clicca sul secondo e sul quarto tempo (1.2 e 1.4). Poi Avanti.",
   "target": NOTE_EDITOR, "azione": "guarda"},
  {"testo": "Aggiungi il charleston in levare", "bolla": "Riga Hihat: tra un tempo e l'altro",
   "spiega": "Nella riga Hihat clicca a metà tra un tempo e l'altro (le caselle subito dopo ogni cassa, in mezzo). Dà il groove. Poi Avanti.",
   "target": NOTE_EDITOR, "azione": "guarda"},
  {"testo": "Fai partire la clip", "bolla": "Clicca il triangolino ▶",
   "spiega": "Il triangolino a sinistra della clip la lancia. Gira in loop finché non la fermi.",
   "target": LAUNCH(0, 0), "azione": "click"},
  {"testo": "Ascolta e correggi", "spiega": "Mentre suona puoi aggiungere o togliere note con la matita: il cambiamento si sente subito. Quando ti piace premi Avanti.",
   "target": NOTE_EDITOR, "azione": "guarda"},
  {"testo": "Ferma tutto", "bolla": "Stop (o barra spaziatrice)", "spiega": "Stop ferma la musica.", "target": {"aid": "Transport.Stop"}, "azione": "click"},
 ],
 "fine": "Hai fatto il tuo primo beat! Prossimo passo: la lezione 3 con il synth Drift."})

# 2 ---------------------------------------------------------------
save("02_synth_drift.json", {
 "titolo": "3 · Il primo synth: Drift (basso e melodie)",
 "descrizione": "Carichi il synth Drift sulla traccia 2, lo suoni con la tastiera del computer e scrivi un giro di basso.",
 "passi": [
  {"testo": "Seleziona la traccia 2", "bolla": "Clicca sul nome della traccia 2",
   "spiega": "Lo strumento andrà sulla traccia selezionata.", "target": TITLE(1), "azione": "click"},
  {"testo": "Clicca «Tutto» nel Browser", "bolla": "Clicca Tutto", "spiega": "Così la ricerca guarda in tutta la libreria.", "target": {"sidebar": 0}, "azione": "click"},
  {"testo": "Clicca nella ricerca del Browser", "bolla": "Clicca qui e scrivi: Drift",
   "spiega": "La ricerca è il modo più veloce per trovare qualsiasi cosa (scorciatoia Ctrl+F). Scrivi Drift.",
   "target": SEARCH, "azione": "click", "attendi": {"esiste": RESULT("Drift")}},
  {"testo": "Trascina Drift sulla traccia 2", "bolla": "Trascina Drift sulla traccia 2 (o doppio clic)",
   "spiega": "Drift è un synth semplice e caldo, perfetto per bassi e pad.",
   "target": {"name": "Drift", "ct": 50029, "in_aid": "ContentBrowser"}, "target2": TITLE(1), "azione": "drag",
   "attendi": {"esiste": DEV("Drift")}},
  {"testo": "Accendi la Tastiera MIDI del computer", "bolla": "Accendi (tasto M)",
   "spiega": "Così la tastiera del PC diventa un pianoforte.", "target": {"aid": "Transport.ComputerMidiKeyboard"}, "azione": "click"},
  {"testo": "Arma la traccia 2", "bolla": "Arma la traccia (cerchio)",
   "spiega": "La traccia «armata» riceve le note che suoni. Di solito si arma da sola quando la selezioni.",
   "target": {"aid": "SessionView.Track[1].Mixer.Arm"}, "azione": "click",
   "salta_se": {"esiste": {"aid": "SessionView.Track[1].TitleBar", "name_contains": "Armata"}}},
  {"testo": "Suona con la tastiera del PC", "spiega": "Premi A S D F G H J K: sono le note bianche (do re mi fa…). W E T Y U sono le nere. Z abbassa di un'ottava (per i bassi premi Z due volte), X la alza. Prova! Poi Avanti.",
   "target": DEV("Drift"), "azione": "guarda"},
  {"testo": "Gira le manopole e senti cosa cambia", "spiega": "La sezione del filtro (Freq) rende il suono più cupo o più brillante. L'inviluppo (Attack/Decay/Sustain/Release) decide come il suono nasce e muore. Passa il mouse su una manopola e leggi la Finestra Info in basso a sinistra.",
   "target": DEV("Drift"), "azione": "guarda"},
  {"testo": "Crea una clip sulla traccia 2", "bolla": "Doppio clic: nuova clip",
   "spiega": "Qui scriverai il giro di basso.", "target": SLOT(1, 0), "azione": "double",
   "attendi": {"nome_contiene": [SLOT(1, 0), "Clip"]}},
  {"testo": "Disegna qualche nota", "bolla": "Con la matita clicca nella griglia",
   "spiega": "Più in alto = nota più acuta. Per un basso house prova note corte sul levare (tra un tempo e l'altro). Per allungare una nota trascina il suo bordo destro. Poi Avanti.",
   "target": NOTE_EDITOR, "azione": "guarda"},
  {"testo": "Fai partire la scena 1", "bolla": "Lancia la scena: suonano batteria e basso insieme",
   "spiega": "Il lanciatore della scena avvia tutte le clip della riga insieme.",
   "target": {"aid": "SessionView.MainTrack.SceneControl", "pick": 0}, "azione": "click"},
  {"testo": "Ferma tutto", "bolla": "Stop", "spiega": "", "target": {"aid": "Transport.Stop"}, "azione": "click"},
 ],
 "fine": "Ottimo! Hai suonato e scritto con un synth. Nella lezione 4 l'AI di Magenta crea dei ritmi per te."})

# 3 ---------------------------------------------------------------
MAG = DEV("magenta")
MB = [973, 190]
def mz(box, lab=""):
    return {"dentro": MAG, "box": box, "base": MB, "etichetta": lab}
GEN_SLOT = {"aid_re": r"SessionView\.Track\[0\]\.Slot\[\d+\]", "name_contains": "GENERATE", "pick": 0}
save("03_magenta.json", {
 "requisito": "magenta",
 "titolo": "4 · Magenta Studio: l'AI crea ritmi per te",
 "descrizione": "Usi il plugin AI Magenta Studio per generare 8 varianti di batteria nella traccia 1. Serve la batteria della lezione 2 sulla traccia 1.",
 "passi": [
  {"testo": "Seleziona la traccia 2", "bolla": "Clicca sul nome della traccia 2",
   "spiega": "Magenta va su una traccia MIDI; poi manderà le clip che crea alla traccia della batteria.",
   "target": TITLE(1), "azione": "click", "salta_se": {"esiste": MAG}},
  {"testo": "Clicca «Tutto» nel Browser", "bolla": "Clicca Tutto", "spiega": "Così la ricerca guarda in tutta la libreria.", "target": {"sidebar": 0}, "azione": "click", "salta_se": {"esiste": MAG}},
  {"testo": "Cerca Magenta nel Browser", "bolla": "Clicca qui e scrivi: magenta",
   "spiega": "", "target": SEARCH, "azione": "click", "attendi": {"esiste": RESULT("magenta")}, "salta_se": {"esiste": MAG}},
  {"testo": "Trascina Magenta Studio sulla traccia 2", "bolla": "Trascina (o doppio clic)",
   "spiega": "Il caricamento dura qualche secondo: è un'app intera dentro Ableton.",
   "target": RESULT("magenta"), "target2": TITLE(1), "azione": "drag", "attendi": {"esiste": MAG}},
  {"testo": "Scegli lo strumento GENERATE", "bolla": "Clicca GENERATE",
   "spiega": "GENERATE crea frasi di 4 battute da zero, senza bisogno di darle niente.",
   "target": mz([108, 95, 206, 111]), "azione": "click"},
  {"testo": "Scegli il tipo: Drums", "bolla": "Clicca Drums",
   "spiega": "Drums = ritmi di batteria. Melody = melodie (servono per un synth).",
   "target": mz([222, 77, 302, 103]), "azione": "click"},
  {"testo": "Scegli dove mettere le clip: la traccia della batteria", "bolla": "Choose Track → la traccia 1 (il kit)",
   "spiega": "Apri il menu e scegli la traccia 1 col kit di batteria. Poi Avanti.",
   "target": mz([318, 78, 496, 104]), "azione": "guarda"},
  {"testo": "Scegli lo slot di partenza", "bolla": "Choose Clip → Slot 2",
   "spiega": "Le clip verranno messe a partire da questo slot. Scegli Slot 2 per non toccare il tuo beat nello slot 1. Poi Avanti.",
   "target": mz([318, 114, 496, 140]), "azione": "guarda"},
  {"testo": "Variations e Temperature", "spiega": "Variations = quante varianti crea (8 = slot dal 2 al 9). Temperature = creatività: 1.0 normale, più alta = più strano e sorprendente. Poi Avanti.",
   "target": mz([746, 60, 930, 170]), "azione": "guarda"},
  {"testo": "Premi Generate!", "bolla": "Generate",
   "spiega": "L'AI lavora qualche secondo e riempie gli slot della traccia 1 con clip chiamate «1/8 GENERATE», «2/8 GENERATE»…",
   "target": mz([522, 79, 722, 124]), "azione": "click", "attendi": {"esiste": GEN_SLOT}},
  {"testo": "Ascolta la prima variante", "bolla": "Clicca il triangolino ▶",
   "spiega": "Lanciale una alla volta e tieni quelle che ti piacciono. Le altre le puoi cancellare (selezionale e premi Canc).",
   "target": {"dentro": GEN_SLOT, "box": [0, 0, 18, 17], "base": [93, 17]}, "azione": "click"},
  {"testo": "Gli altri strumenti di Magenta", "spiega": "CONTINUE = continua un tuo beat o melodia · DRUMIFY = crea una batteria che segue il ritmo di una clip · GROOVE = rende la batteria più umana · INTERPOLATE = fonde due clip. Funzionano tutti come GENERATE: scegli traccia e clip, poi il pulsante.",
   "target": mz([108, 53, 206, 153]), "azione": "guarda"},
  {"testo": "Ferma tutto", "bolla": "Stop", "spiega": "", "target": {"aid": "Transport.Stop"}, "azione": "click"},
 ],
 "fine": "Fatto! Hai usato l'AI per creare ritmi. Ora prova a mischiare le tue idee con le sue."})

# 4 ---------------------------------------------------------------
save("04_effetti.json", {
 "titolo": "5 · Effetti: filtro e riverbero",
 "descrizione": "Aggiungi un Auto Filter alla batteria e mandi un po' di suono al riverbero con le mandate.",
 "passi": [
  {"testo": "Seleziona la traccia 1", "bolla": "Clicca sul nome della traccia 1", "spiega": "L'effetto andrà su questa traccia.", "target": TITLE(0), "azione": "click"},
  {"testo": "Clicca «Tutto» nel Browser", "bolla": "Clicca Tutto", "spiega": "Così la ricerca guarda in tutta la libreria.", "target": {"sidebar": 0}, "azione": "click"},
  {"testo": "Cerca Auto Filter", "bolla": "Clicca qui e scrivi: auto filter", "spiega": "", "target": SEARCH, "azione": "click",
   "attendi": {"esiste": {"name_re": "^Auto Filter$", "ct": 50029, "in_aid": "ContentBrowser"}}},
  {"testo": "Trascina Auto Filter sulla traccia 1", "bolla": "Trascina sulla traccia 1 (o doppio clic)",
   "spiega": "Gli effetti si mettono in fila dopo lo strumento, da sinistra a destra.",
   "target": {"name_re": "^Auto Filter$", "ct": 50029, "in_aid": "ContentBrowser"}, "target2": TITLE(0), "azione": "drag",
   "attendi": {"esiste": DEV("Auto Filter")}},
  {"testo": "Fai partire il beat", "bolla": "Lancia la clip", "spiega": "Così senti l'effetto mentre lo regoli.", "target": LAUNCH(0, 0), "azione": "click"},
  {"testo": "Muovi la frequenza del filtro", "spiega": "Trascina su e giù la manopola grande della frequenza: abbassandola il suono diventa cupo e lontano, alzandola torna pieno. È il trucco classico per i break. Poi Avanti.",
   "target": DEV("Auto Filter"), "azione": "guarda"},
  {"testo": "Manda la batteria al riverbero", "bolla": "Trascina in su la mandata A",
   "spiega": "La mandata A manda una parte del suono alla traccia A-Reverb. Più la alzi, più la batteria suona «in una stanza grande». Poco è meglio! Poi Avanti.",
   "target": {"aid": "SessionView.Track[0].Mixer.Send[0]"}, "azione": "guarda"},
  {"testo": "Il riverbero vero e proprio", "bolla": "Traccia di ritorno A-Reverb",
   "spiega": "Qui c'è il riverbero condiviso: tutte le tracce possono mandarci suono con la loro mandata A.",
   "target": {"aid": "SessionView.ReturnTrack[0].TitleBar"}, "azione": "guarda"},
  {"testo": "Ferma tutto", "bolla": "Stop", "spiega": "", "target": {"aid": "Transport.Stop"}, "azione": "click"},
 ],
 "fine": "Ora sai usare effetti e mandate!"})

# 5 ---------------------------------------------------------------
VOL = {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Volume", "pick": 0}
save("05_mixer.json", {
 "titolo": "6 · Il mixer: volume, pan, solo, mute",
 "descrizione": "Impari i comandi del mixer per bilanciare le tracce.",
 "passi": [
  {"testo": "Volume della traccia", "spiega": "Trascina in su o in giù per alzare o abbassare. Il numero indica i dB: 0 dB è il massimo pulito, sopra rischi di distorcere.", "target": VOL, "azione": "guarda"},
  {"testo": "Pan", "spiega": "Sposta il suono a sinistra o a destra nello stereo. Doppio clic per rimetterlo al centro.", "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Pan", "pick": 0}, "azione": "guarda"},
  {"testo": "Accendi/spegni (mute)", "bolla": "Prova a cliccare: la traccia si spegne", "spiega": "Il pulsante col numero è l'Attivatore: spento = traccia muta. Riclicca per riaccenderla.", "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Activator", "pick": 0}, "azione": "guarda"},
  {"testo": "Solo", "spiega": "S = senti solo questa traccia. Utile per lavorare su un suono alla volta.", "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Solo", "pick": 0}, "azione": "guarda"},
  {"testo": "Arma registrazione", "spiega": "Il cerchio prepara la traccia a registrare (note dalla tastiera o audio).", "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Arm", "pick": 0}, "azione": "guarda"},
  {"testo": "La traccia Main", "spiega": "È l'uscita finale: tutto passa da qui. Tieni d'occhio che il misuratore non vada nel rosso.", "target": {"aid": "SessionView.MainTrack.Mixer.Volume"}, "azione": "guarda"},
 ],
 "fine": "Mixer imparato!"})

# 6 ---------------------------------------------------------------
save("06_arrangiamento.json", {
 "titolo": "7 · Dalla Sessione all'Arrangiamento",
 "descrizione": "Passi alla vista Arrangiamento, dove le idee diventano un brano completo dall'inizio alla fine.",
 "passi": [
  {"testo": "Premi il tasto Tab", "spiega": "Prima clicca una volta su una zona vuota di Ableton, poi premi Tab: passi alla vista Arrangiamento.",
   "target": {"aid": "SessionView"}, "azione": "guarda", "attendi": {"esiste": {"aid": "ArrangementView"}}},
  {"testo": "Questa è la vista Arrangiamento", "spiega": "Il tempo scorre da sinistra a destra, come in un video. Ogni riga è una traccia (le stesse della Sessione).", "target": {"aid": "ArrangementView"}, "azione": "guarda"},
  {"testo": "Registrare la Sessione nell'Arrangiamento", "bolla": "Registrazione dell'Arrangiamento",
   "spiega": "Il modo più semplice: attivi questo pulsante, torni in Sessione (Tab) e lanci le clip/scene come una performance. Ableton scrive tutto nella linea del tempo.",
   "target": {"aid": "Transport.GlobalRecord"}, "azione": "guarda"},
  {"testo": "Modalità Automazione", "spiega": "Mostra le linee di automazione: disegni come cambia un parametro nel tempo (es. il filtro che si apre piano piano). Tasto rapido: A.", "target": {"aid": "ArrangementView.AutomationModeButton"}, "azione": "guarda"},
  {"testo": "Loop dell'Arrangiamento", "spiega": "Fa ripetere una zona del brano mentre ci lavori.", "target": {"aid": "Transport.SongLoopSwitch"}, "azione": "guarda"},
  {"testo": "Torna in Sessione con Tab", "spiega": "Premi di nuovo Tab.", "target": {"aid": "ArrangementView"}, "azione": "guarda", "attendi": {"esiste": {"aid": "SessionView"}}},
 ],
 "fine": "Ora sai passare dalle idee al brano!"})

# 7 ---------------------------------------------------------------
save("07_salva_esporta.json", {
 "titolo": "8 · Salvare ed esportare il brano",
 "descrizione": "Salvi il progetto e lo esporti in WAV/MP3 da ascoltare o portare in console.",
 "passi": [
  {"testo": "Apri il menu File", "bolla": "File", "spiega": "", "target": MENU("File"), "azione": "click"},
  {"testo": "Salva Live Set come…", "bolla": "Salva Live Set come…", "spiega": "Scegli una cartella e un nome. Da ora in poi basta Ctrl+S per salvare.", "target": MENU_RE("^Salva Live Set come"), "azione": "click"},
  {"testo": "Scegli nome e cartella, poi Salva", "spiega": "Quando hai salvato premi Avanti.", "target": None, "azione": "guarda"},
  {"testo": "Apri di nuovo il menu File", "bolla": "File", "spiega": "", "target": MENU("File"), "azione": "click"},
  {"testo": "Esporta Audio/Video…", "bolla": "Esporta Audio/Video…", "spiega": "Scorciatoia: Ctrl+Shift+R.", "target": MENU_RE("^Esporta Audio/Video"), "azione": "click"},
  {"testo": "Impostazioni di esportazione", "spiega": "Tracce: Main (tutto il brano). Formato WAV a 24 bit per la qualità massima; puoi anche spuntare MP3. Poi Esporta, scegli la cartella e il nome. Quando hai finito premi Avanti.", "target": None, "azione": "guarda"},
 ],
 "fine": "Brano esportato! Lo trovi nella cartella che hai scelto."})
print("ok", sorted(os.listdir(D)))
