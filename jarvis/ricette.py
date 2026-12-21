"""Ricette affidabili: per le richieste più comuni i passi sono scritti a mano (niente invenzioni dell'AI)."""
import re

DISPOSITIVI = [
    # (parole chiave, nome in Ableton, tipo)
    (["compressore", "compressor", "compressione"], "Compressor", "effetto"),
    (["glue"], "Glue Compressor", "effetto"),
    (["riverbero ibrido", "hybrid reverb"], "Hybrid Reverb", "effetto"),
    (["riverbero", "reverb", "riverb"], "Reverb", "effetto"),
    (["echo"], "Echo", "effetto"),
    (["delay", "eco", "ritardo"], "Delay", "effetto"),
    (["equalizzatore", "equalizer", "eq eight", " eq", "eq "], "EQ Eight", "effetto"),
    (["auto filter", "filtro", "filter"], "Auto Filter", "effetto"),
    (["saturatore", "saturator", "saturazione", "calore"], "Saturator", "effetto"),
    (["roar", "distorsione", "distortion"], "Roar", "effetto"),
    (["drum buss"], "Drum Buss", "effetto"),
    (["limiter", "limitatore"], "Limiter", "effetto"),
    (["utility"], "Utility", "effetto"),
    (["chorus"], "Chorus-Ensemble", "effetto"),
    (["phaser", "flanger"], "Phaser-Flanger", "effetto"),
    (["gate"], "Gate", "effetto"),
    (["vocoder"], "Vocoder", "effetto"),
    (["beat repeat"], "Beat Repeat", "effetto"),
    (["redux", "bitcrusher"], "Redux", "effetto"),
    (["drift"], "Drift", "strumento"),
    (["wavetable"], "Wavetable", "strumento"),
    (["operator"], "Operator", "strumento"),
    (["analog"], "Analog", "strumento"),
    (["meld"], "Meld", "strumento"),
    (["simpler"], "Simpler", "strumento"),
    (["sampler"], "Sampler", "strumento"),
    (["drum rack"], "Drum Rack", "strumento"),
    (["collision"], "Collision", "strumento"),
    (["electric", "piano elettrico"], "Electric", "strumento"),
    (["tension"], "Tension", "strumento"),
    (["arpeggiatore", "arpeggiator"], "Arpeggiator", "midi"),
    (["chord", "accordi automatici"], "Chord", "midi"),
    (["magenta"], "magenta", "midi"),
]

SIDEBAR_IDX = {'Tutto': 0, 'Suoni': 1, 'Drums': 2, 'Strumenti': 3, 'Effetti Audio': 4, 'Effetti MIDI': 5, 'Modulatori': 6, 'Max for Live': 7, 'Plug-in': 8, 'Clip': 9, 'Campioni': 10, 'Groove': 11, 'Accordature': 12, 'Modelli': 13}

CATEGORIE = [
    (["drum", "batteri", "kit", "cassa", "kick", "rullante", "snare", "hihat", "charleston"], "Drums",
     "Ci sono i kit completi (file .adg) e i singoli colpi: cassa, rullante, clap, charleston."),
    (["plugin", "plug-in", "vst"], "Plug-in", "Qui compaiono i plugin esterni (VST). Se non ci sono, vanno attivati in Opzioni > Impostazioni > Plug-in."),
    (["effetti midi", "effetto midi", "arpeggiatore"], "Effetti MIDI", "Effetti che lavorano sulle note: Arpeggiator, Chord, Scale, Random…"),
    (["effett", "riverbero", "delay", "compressore", "filtro", "eq"], "Effetti Audio", "Riverbero, delay, compressore, EQ, filtri, distorsioni…"),
    (["strument", "synth", "sintetizzator", "drift", "wavetable", "operator", "piano"], "Strumenti", "Synth e campionatori: Drift, Wavetable, Operator, Analog, Meld, Simpler…"),
    (["campion", "sample", "loop"], "Campioni", "File audio pronti: loop, colpi singoli, voci."),
    (["suoni", "preset", "suono"], "Suoni", "Suoni pronti divisi per tipo: Bass, Lead, Pad, Keys…"),
    (["max for live", "m4l"], "Max for Live", "Dispositivi Max for Live (come Magenta Studio)."),
    (["groove", "swing"], "Groove", "I groove per dare swing alle clip."),
    (["libreria utente", "miei file", "user library"], "Libreria Utente", "I tuoi preset e file salvati."),
    (["preferiti"], "Preferiti", "Le cose che hai segnato come preferite."),
]

COMANDI = [
    (["tempo", "bpm"], {"aid": "Transport.Tempo"}, "Il Tempo (BPM) è in alto a sinistra: trascina su/giù o doppio clic e scrivi il numero."),
    (["metronomo"], {"aid": "Transport.Metronome"}, "Il metronomo è questo pulsante, vicino al Tempo."),
    (["play", "avvia", "fai partire"], {"aid": "Transport.Play"}, "Play avvia la musica (anche con la barra spaziatrice)."),
    (["registra", "rec"], {"aid": "Transport.SessionRecord"}, "Questo è il pulsante di registrazione della Sessione."),
    (["tastiera midi", "tastiera del computer", "tastiera del pc"], {"aid": "Transport.ComputerMidiKeyboard"}, "La Tastiera MIDI del computer: accesa, suoni con A S D F G H J K. Tasto rapido M."),
    (["volume"], {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Volume", "pick": 0}, "Il volume di ogni traccia è nel suo mixer, in basso nella colonna della traccia."),
    (["mixer"], {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer", "pick": 0}, "Il mixer di ogni traccia è nella parte bassa della sua colonna."),
    (["ricerca", "cercare"], {"aid": "ContentBrowser.KeywordEditorSplitter.BrowserToolbar.SearchField"}, "La ricerca del Browser: clicca e scrivi (Ctrl+F)."),
    (["browser"], {"aid": "ContentBrowser"}, "Il Browser è la colonna a sinistra (Ctrl+Alt+B per mostrarlo/nasconderlo)."),
    (["magenta"], {"ct": 50029, "name_contains": "magenta", "in_aid": "ContentBrowser"}, "Magenta: nel Browser, Libreria Utente > Presets > MIDI Effects > Max MIDI Effect, oppure cerca «magenta»."),
]

VERBI_AGGIUNGI = ["metto", "mettere", "aggiung", "carico", "caricare", "inserisc", "inserire", "uso", "usare", "applic", "come si mette"]


def _traccia(q):
    m = re.search(r"tracci[ae]\s*(?:n\.?|numero)?\s*(\d+)", q)
    return int(m.group(1)) - 1 if m else None


def ricetta(domanda):
    """Restituisce una lezione pronta se la domanda corrisponde a una ricetta, altrimenti None."""
    q = " " + domanda.lower().strip() + " "
    t = _traccia(q)
    sel = []
    if t is not None:
        sel = [{"testo": f"Clicca sul nome della traccia {t+1}", "bolla": f"Seleziona la traccia {t+1}",
                "spiega": "Quello che carichi va sulla traccia selezionata.",
                "target": {"aid": f"SessionView.Track[{t}].TitleBar"},
                "target_alt": [{"aid": f"ArrangementView.Track[{t}].TitleBar"}], "richiede": "nessuna",
                "azione": "click"}]
    dest = ({"aid": f"SessionView.Track[{t}].TitleBar"} if t is not None else None)
    if t is None and re.search(r"batteri|drum|beat|kit", q):
        drum = {"aid_re": r"SessionView\.Track\[\d+\]\.TitleBar", "name_re": "Kit|Drum|Rack|808|909|Beat", "pick": 0}
        sel = [{"testo": "Clicca sul nome della traccia della batteria", "bolla": "Seleziona la traccia della batteria",
                "spiega": "Quello che carichi va sulla traccia selezionata.", "target": drum, "azione": "click",
                "se_non_vedo": "Non trovo una traccia di batteria: seleziona tu la traccia giusta e premi Avanti."}]
        dest = drum

    # 0) "dove trovo / dove si trova ..."
    if len(q) < 70 and re.search(r"\bdove (trovo|sono|si trova|si trovano|cerco|posso trovare|stanno|sta|e'|è)\b|\btrovo (le|i|il|la|gli)\b", q):
        cat = None
        for parole, nome, spiega in CATEGORIE:
            if any(p in q for p in parole):
                cat = (nome, spiega); break
        if cat:
            nome, spiega = cat
            lista = {"ct": 50023, "in_aid": "ContentBrowser", "pick": -1}
            return {"titolo": f"Dove trovo: {nome}", "descrizione": "",
                    "risposta": f"Nel Browser a sinistra, alla voce «{nome}». {spiega}",
                    "passi": [
                        {"testo": f"Clicca «{nome}» nel Browser", "bolla": f"Clicca {nome}", "spiega": spiega,
                         "target": {"sidebar": SIDEBAR_IDX.get(nome, 0)}, "azione": "click",
                         "se_non_vedo": "Se non vedi il Browser premi Ctrl+Alt+B."},
                        {"testo": "Ecco l'elenco", "bolla": "Qui ci sono: trascinane uno su una traccia",
                         "spiega": "Clicca una volta su un elemento per ascoltare l'anteprima. Trascinalo su una traccia (o doppio clic) per caricarlo. Poi Avanti.",
                         "target": lista, "azione": "guarda"}]}
        for parole, spec, testo in COMANDI:
            if any(p in q for p in parole):
                return {"titolo": "Dove si trova", "descrizione": "", "risposta": testo,
                        "passi": [{"testo": "Eccolo, è questo", "bolla": "È qui", "spiega": testo, "target": spec, "azione": "guarda"}]}

    # 1) aggiungere un dispositivo
    if len(q) < 90 and any(v in q for v in VERBI_AGGIUNGI) and not re.search(r"già|gia |passo|schermat|dopo che", q):
        for parole, nome, tipo in DISPOSITIVI:
            if any(p in q for p in parole):
                res = {"ct": 50029, "name_contains" if nome == "magenta" else "name": nome, "in_aid": "ContentBrowser"}
                dev = {"aid_re": r"TrackView(\.Device\[\d+\])+", "name_contains": nome}
                passi = sel + [
                    {"testo": "Clicca «Tutto» nel Browser", "bolla": "Clicca Tutto", "spiega": "Così la ricerca guarda in tutta la libreria.",
                     "target": {"sidebar": 0}, "azione": "click"},
                    {"testo": f"Clicca nella ricerca e scrivi: {nome}", "bolla": f"Clicca qui e scrivi: {nome}",
                     "spiega": "La ricerca trova subito qualsiasi strumento o effetto (Ctrl+F).",
                     "target": {"aid": "ContentBrowser.KeywordEditorSplitter.BrowserToolbar.SearchField"}, "azione": "click",
                     "attendi": {"esiste": res}},
                    {"testo": f"Trascina {nome} sulla traccia (o doppio clic)", "bolla": f"Trascina {nome} sulla traccia",
                     "spiega": "Con il doppio clic va sulla traccia selezionata. Gli effetti si mettono in fila dopo lo strumento.",
                     "target": res, "target2": dest, "azione": "drag", "attendi": {"esiste": dev}},
                    {"testo": f"Ecco {nome}!", "spiega": "Passa il mouse sulle manopole e leggi la Finestra Info in basso a sinistra: Ableton ti spiega ogni parametro. Poi Avanti.",
                     "target": dev, "azione": "guarda"},
                ]
                dove = {"effetto": "Effetti Audio", "strumento": "Strumenti", "midi": "Effetti MIDI"}[tipo]
                return {"titolo": f"Aggiungi {nome}", "descrizione": "", "passi": passi,
                        "risposta": f"{nome} lo trovi nel Browser a sinistra (categoria {dove}, oppure cercandolo). "
                                    f"Si aggiunge trascinandolo sulla traccia o con doppio clic. Premi «Guidami» e ti illumino i tasti."}

    # 2) nuova traccia
    m = re.search(r"(nuova|aggiung\w*|crea\w*|inserisc\w*)\s+(una\s+)?tracci\w*\s*(midi|audio|di ritorno|ritorno)?", q)
    if m:
        tipo = (m.group(3) or "midi").replace("ritorno", "di Ritorno").replace("di di", "di")
        voce = {"midi": "Inserisci Traccia MIDI", "audio": "Inserisci Traccia Audio"}.get(tipo, "Inserisci Traccia di Ritorno")
        cnt = {"aid_re": r"SessionView\.Track\[\d+\]\.TitleBar"} if tipo in ("midi", "audio") else {"aid_re": r"SessionView\.ReturnTrack\[\d+\]\.TitleBar"}
        return {"titolo": voce, "descrizione": "", "risposta": f"Menu Crea → {voce} (oppure Ctrl+Shift+T per MIDI, Ctrl+T per audio). Ti illumino i tasti:", "passi": [
            {"testo": "Apri il menu Crea", "bolla": "Clicca Crea", "spiega": "Qui si creano tracce, scene e clip.",
             "target": {"menubar": 2}, "azione": "click"},
            {"testo": f"Clicca «{voce}»", "bolla": voce, "spiega": "La nuova traccia compare a destra di quella selezionata.",
             "target": {"aid": {"Inserisci Traccia MIDI": "794", "Inserisci Traccia Audio": "793"}.get(voce, "795"), "ct": 50011}, "azione": "click", "attendi": {"aumenta": cnt}},
        ]}

    # 3) tempo / bpm
    if re.search(r"\b(bpm|tempo del brano|velocit[aà] del brano|cambi\w* (il )?tempo)\b", q):
        return {"titolo": "Cambiare il tempo (BPM)", "descrizione": "", "risposta": "Il tempo si cambia nel campo Tempo in alto a sinistra (dove c'è scritto 120.00).", "passi": [
            {"testo": "Questo è il Tempo", "bolla": "Trascina su/giù, oppure doppio clic e scrivi il numero",
             "spiega": "Trascina col mouse in su o in giù, oppure fai doppio clic, scrivi il numero (es. 124) e premi Invio. Poi Avanti.",
             "target": {"aid": "Transport.Tempo"}, "azione": "guarda"}]}

    # 4) metronomo
    if "metronomo" in q or "click" in q and "tempo" in q:
        return {"titolo": "Metronomo", "descrizione": "", "risposta": "Il metronomo è il pulsante con i due pallini in alto a sinistra, vicino al Tempo.", "passi": [
            {"testo": "Clicca il Metronomo", "bolla": "Metronomo on/off", "spiega": "Segna i battiti con un tic tac mentre suoni.",
             "target": {"aid": "Transport.Metronome"}, "azione": "click"}]}

    # 5) registrare
    if re.search(r"\bregistr", q):
        return {"titolo": "Registrare una clip", "descrizione": "", "risposta": "Per registrare: armi la traccia, premi il pulsante di registrazione della Sessione, suoni, poi Stop.", "passi": [
            {"testo": "Arma la traccia", "bolla": "Arma la traccia (cerchio)", "spiega": "La traccia armata riceve quello che suoni.",
             "target": {"aid_re": r"SessionView\.Track\[\d+\]\.Mixer\.Arm", "pick": 0}, "azione": "click"},
            {"testo": "Clicca il pulsante di registrazione della Sessione", "bolla": "Registrazione della Sessione",
             "spiega": "Parte la registrazione in uno slot vuoto della traccia armata. Suona, poi premi Stop.",
             "target": {"aid": "Transport.SessionRecord"}, "azione": "click"},
            {"testo": "Quando hai finito premi Stop", "bolla": "Stop", "spiega": "", "target": {"aid": "Transport.Stop"}, "azione": "click"}]}
    return None
