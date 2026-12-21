"""Glossario affidabile: spiegazioni brevi e corrette dei concetti base (risposta immediata, senza AI)."""
import re

G = [
 (["sidechain", "side chain", "side-chain", "pompa", "pumping", "ducking"],
  "Sidechain: un compressore su una traccia (es. il basso o un pad) viene «comandato» da un'altra traccia (di solito la cassa). "
  "Ogni volta che suona la cassa, il basso si abbassa per un attimo e poi risale. Così cassa e basso non si coprono e nasce "
  "l'effetto «pompa» tipico della house. In Ableton: metti un Compressor sul basso, apri la sezione Sidechain (freccetta in alto a sinistra "
  "del compressore), accendila e in «Audio From» scegli la traccia della cassa."),
 (["riverbero", "reverb"],
  "Riverbero (Reverb): simula lo spazio, la «stanza» in cui suona il suono. Poco riverbero = suono vicino e asciutto; tanto = lontano, "
  "in una sala grande. Di solito si usa sulla traccia di ritorno A-Reverb e ci si manda il suono con la manopola Mandata A."),
 (["delay", "eco"],
  "Delay: ripete il suono dopo un po' di tempo, come un'eco. Si può sincronizzare al tempo del brano (1/4, 1/8…). Il Feedback decide quante ripetizioni."),
 (["compressore", "compressor", "compressione"],
  "Compressore: abbassa automaticamente i picchi di volume quando superano una soglia (Threshold). Rende il suono più compatto e costante. "
  "Ratio = quanto comprime; Attack/Release = quanto velocemente interviene e rilascia; Gain/Makeup = rialza il volume dopo."),
 (["equalizzatore", "eq eight", "equalizzazione", " eq "],
  "Equalizzatore (EQ Eight): alza o abbassa zone di frequenze. Bassi (20–250 Hz), medi, alti (sopra 5 kHz). "
  "Trucco base: togli i bassi inutili (filtro passa-alto) da tutto ciò che non è cassa o basso, così il mix è più pulito."),
 (["filtro", "cutoff", "taglio", "risonanza", "auto filter"],
  "Filtro: toglie una parte delle frequenze. Passa-basso (Low-pass) lascia passare i bassi e taglia gli alti: il suono diventa cupo. "
  "Passa-alto (High-pass) fa il contrario. Frequency/Cutoff = dove taglia; Resonance = enfatizza la zona del taglio (suono più «acido»)."),
 (["quantizza", "quantizzazione", "quantize"],
  "Quantizzare: sposta le note sulla griglia per metterle perfettamente a tempo. In Ableton: seleziona le note o la clip e premi Ctrl+U."),
 (["bpm", "tempo del brano"],
  "BPM (battiti al minuto): la velocità del brano. House 120–126, techno 125–135, deep/minimal spesso 120–124. Si cambia nel campo Tempo in alto a sinistra."),
 (["clip"],
  "Clip: un pezzo di musica (note MIDI o audio) dentro uno slot. In Sessione le clip girano in loop finché non le fermi."),
 (["scena", "scene"],
  "Scena: una riga orizzontale della Vista Sessione. Lanciando la scena (a destra, nella colonna Main) partono insieme tutte le clip di quella riga: ottimo per strofa, ritornello, break."),
 (["traccia midi", "traccia audio", "differenza tra midi e audio"],
  "Traccia MIDI: contiene note (istruzioni), serve uno strumento che le suoni (Drift, Drum Rack…). Traccia Audio: contiene suoni registrati o campioni (file WAV/MP3)."),
 (["midi"],
  "MIDI: non è un suono ma un insieme di istruzioni (quale nota, quando, quanto forte, quanto lunga). Lo strumento virtuale trasforma il MIDI in suono. Puoi cambiare suono senza riscrivere le note."),
 (["warp", "warping"],
  "Warp: adatta un campione audio al tempo del brano senza cambiarne l'intonazione. Modalità Beats per batterie, Complex per brani interi, Re-Pitch come un giradischi (cambia anche l'intonazione)."),
 (["automazione", "automation"],
  "Automazione: disegni come cambia un parametro nel tempo (volume che sale, filtro che si apre). In Arrangiamento premi A per vedere le linee e disegna i punti."),
 (["mandata", "mandate", "send", "traccia di ritorno", "return"],
  "Mandate e tracce di ritorno: invece di mettere un riverbero su ogni traccia, ne metti uno sulla traccia di ritorno (A-Reverb) e da ogni traccia mandi «un po'» di suono con la manopola Mandata A. Risparmi CPU e il mix suona più unito."),
 (["drum rack"],
  "Drum Rack: lo strumento per la batteria. Ha 16 pad, ogni pad contiene un suono (cassa, rullante, charleston…). Ogni pad corrisponde a una nota MIDI."),
 (["synth", "sintetizzatore"],
  "Synth (sintetizzatore): crea il suono da zero. Gli oscillatori generano l'onda, il filtro la scolpisce, l'inviluppo decide come nasce e muore, gli LFO lo fanno muovere. In Ableton: Drift (facile), Wavetable, Operator, Analog, Meld."),
 (["oscillatore"],
  "Oscillatore: la parte del synth che genera l'onda di base. Sine (sinusoide) = morbida e pulita, ottima per i sub-bassi; Saw (dente di sega) = brillante e ricca; Square (quadra) = vuota, «da videogioco»."),
 (["inviluppo", "adsr", "attack", "release", "decay", "sustain"],
  "Inviluppo ADSR: Attack = quanto ci mette il suono ad arrivare al massimo; Decay = quanto scende dopo; Sustain = il livello mentre tieni la nota; Release = quanto dura dopo che lasci la nota."),
 (["lfo"],
  "LFO: un'onda lentissima che non si sente ma muove un parametro (es. il filtro o il volume) avanti e indietro. Crea movimento e «respiro» nel suono."),
 (["velocity", "dinamica delle note"],
  "Velocity: quanto forte è suonata una nota (1–127). Variare la velocity del charleston rende il groove più umano."),
 (["groove", "swing"],
  "Groove/Swing: sposta leggermente alcune note dalla griglia per dare un andamento meno meccanico, più «ballabile». In Ableton c'è la Raccolta di Groove e il menu Groove nella clip."),
 (["campione", "sample", "campionamento"],
  "Campione (sample): un file audio (una cassa, un loop, una voce) che puoi usare nel brano. Si suona con Simpler o Sampler, o si mette in una traccia audio."),
 (["limiter"],
  "Limiter: un compressore estremo che impedisce al suono di superare un livello. Si mette sulla traccia Main alla fine per alzare il volume senza distorsione."),
 (["saturazione", "saturator", "saturatore"],
  "Saturazione: aggiunge armoniche e calore, come un amplificatore spinto. Poca saturazione rende il suono più presente e «analogico»."),
 (["pan", "stereo"],
  "Pan: sposta un suono a sinistra o a destra nello stereo. Cassa e basso di solito al centro; percussioni e effetti un po' ai lati per dare larghezza."),
 (["db", "decibel", "headroom", "clipping", "distorce"],
  "dB e headroom: i misuratori non devono arrivare al rosso (0 dB sulla traccia Main), altrimenti il suono distorce (clipping). Lascia margine: mixa con il Main intorno a -6 dB e alza alla fine con il Limiter."),
 (["latenza", "buffer", "ritardo quando suono"],
  "Latenza: il ritardo tra quando premi un tasto e quando senti il suono. Si riduce in Opzioni > Impostazioni > Audio abbassando la Dimensione del Buffer (es. 128 o 256 campioni), con un driver ASIO."),
 (["vst", "plugin"],
  "Plugin VST: strumenti o effetti di altre aziende che funzionano dentro Ableton. Si attivano in Opzioni > Impostazioni > Plug-in e si trovano nel Browser alla voce Plug-in."),
 (["sessione", "arrangiamento", "session view", "arrangement"],
  "Sessione e Arrangiamento: la Sessione è una griglia di clip per provare idee e fare loop; l'Arrangiamento è la linea del tempo dove costruisci il brano dall'inizio alla fine. Si passa dall'una all'altra con Tab."),
 (["freeze", "congela"],
  "Congela traccia (Freeze): Ableton «registra» temporaneamente la traccia in audio per risparmiare CPU. Utile quando il computer fatica."),
 (["consolida"],
  "Consolida (Ctrl+J): unisce più clip selezionate in una sola clip."),
 (["esport", "bounce", "render"],
  "Esportare: File > Esporta Audio/Video (Ctrl+Shift+R). Scegli Main per tutto il brano, formato WAV 24 bit per la qualità; puoi aggiungere MP3."),
 (["magenta"],
  "Magenta Studio: il plugin AI di Google che hai installato. Lavora su clip MIDI: Generate crea 4 battute da zero, Continue continua una tua idea, Drumify crea una batteria dal ritmo di una clip, Groove la umanizza, Interpolate fonde due clip. C'è una lezione apposta."),
 (["metronomo"],
  "Metronomo: il tic tac che segna i battiti. Si accende con il pulsante a due pallini in alto a sinistra, vicino al Tempo."),
]

DOMANDA_TEORICA = re.compile(r"(cos[' ]?[eèé]|cosa [eèé]|che cos|a cosa serv|cosa significa|significato|spiegami|che vuol dire|cosa vuol dire|differenza|perch[eé])")


def cerca(domanda):
    q = " " + domanda.lower() + " "
    f = faq(domanda)
    if f:
        return f
    if not DOMANDA_TEORICA.search(q):
        return None
    best, score = None, 0
    for parole, testo in G:
        sc = max((len(p) for p in parole if p in q), default=0)
        if sc > score:
            best, score = testo, sc
    return best


def come_testo():
    return "\n".join(f"- {t}" for _, t in G) + "\n" + "\n".join(f"- {t}" for _, t in FAQ)


# Domande frequenti pratiche: (parole che devono esserci TUTTE (una per gruppo), risposta)
FAQ = [
 ([["cassa", "kick"], ["più forte", "risalt", "emerge", "si sente poco", "non si sente", "sopra"]],
  "Per far risaltare la cassa: 1) alza il Volume della traccia della cassa, oppure abbassa un po' le altre tracce; "
  "2) togli i bassi dalle altre tracce con EQ Eight (filtro passa-alto), così non coprono la cassa; "
  "3) se il basso copre la cassa usa il sidechain: il Compressor va sulla traccia del BASSO (non sulla cassa) e in Sidechain scegli la cassa come sorgente."),
 ([["distor", "rosso", "gracchia", "satura troppo", "clipping"]],
  "Se il suono distorce o il misuratore va nel rosso: abbassa il Volume delle tracce (non il volume del PC) finché la traccia Main non tocca più il rosso. "
  "Tieni il Main intorno a -6 dB e alza alla fine con un Limiter sulla traccia Main."),
 ([["non sento", "nessun suono", "non suona", "non esce", "muto"]],
  "Se non senti niente: 1) controlla che la traccia sia accesa (pulsante col numero arancione) e non in Solo un'altra; "
  "2) una traccia MIDI suona solo se ha uno strumento caricato; 3) in Opzioni > Impostazioni > Audio controlla che il Dispositivo di uscita sia quello giusto; "
  "4) controlla che Live non sia in pausa motore audio (in Impostazioni > Audio, Motore Audio acceso)."),
 ([["plugin", "plug-in", "vst"], ["non compare", "non vedo", "non trovo", "non c'è", "non appare", "installare", "installo"]],
  "Per vedere un plugin VST: Opzioni > Impostazioni > Plug-in, accendi «Usa cartella di sistema VST3» (e/o la cartella VST2 personalizzata), poi premi «Ripeti la scansione». "
  "Lo trovi nel Browser alla voce Plug-in."),
 ([["ritardo", "latenza", "in ritardo"]],
  "Se senti il suono in ritardo quando suoni: Opzioni > Impostazioni > Audio, scegli un driver ASIO e abbassa la Dimensione del Buffer (128 o 256 campioni)."),
 ([["salv"]],
  "Per salvare: File > Salva Live Set (Ctrl+S). La prima volta scegli nome e cartella. Per esportare l'audio: File > Esporta Audio/Video (Ctrl+Shift+R)."),
 ([["annull", "tornare indietro", "ho sbagliato"]],
  "Per annullare l'ultima azione: Ctrl+Z (anche più volte). Per rifare: Ctrl+Y."),
]

def faq(domanda):
    q = domanda.lower()
    for gruppi, testo in FAQ:
        if all(any(w in q for w in g) for g in gruppi):
            return testo
    return None
