# Ableton Live 12 – conoscenze di base (interfaccia in italiano)

## Le due viste
- Vista Sessione (Session View): griglia di "slot" dove metti le clip; ogni colonna è una traccia, ogni riga è una scena. Serve per provare idee e fare loop.
- Vista Arrangiamento (Arrangement View): la linea del tempo da sinistra a destra, dove costruisci il brano completo.
- Si passa da una all'altra col tasto Tab.

## Zone dello schermo
- In alto: barra di Trasporto (Tap, Tempo/BPM, Metrica, Metronomo, Quantizzazione, Play, Stop, Registra, Loop, Modalità Disegno, Tastiera MIDI del computer).
- A sinistra: Browser (Suoni, Drums, Strumenti, Effetti Audio, Effetti MIDI, Max for Live, Plug-in, Campioni...). Mostra/nascondi: Ctrl+Alt+B.
- In basso: Vista Dettaglio. Mostra la catena dei dispositivi (strumenti ed effetti) della traccia selezionata, oppure l'editor della clip. Shift+Tab passa da dispositivi a clip.
- Nel mixer di ogni traccia: Volume, Pan, Mandate (Send A/B verso le tracce di ritorno), Attivatore (accende/spegne la traccia), Solo, Arma Registrazione.

## Tracce
- Traccia MIDI: contiene note; serve uno strumento (es. Drift, Wavetable, Drum Rack). Nuova traccia MIDI: Ctrl+Shift+T (menu Crea).
- Traccia Audio: contiene suoni registrati/campioni. Nuova: Ctrl+T.
- Traccia di Ritorno (A-Reverb, B-Delay...): riceve le mandate, utile per riverbero e delay condivisi. Nuova: Ctrl+Alt+T.
- Traccia Main: l'uscita finale.
- Raggruppa tracce: Ctrl+G.

## Clip e note
- Creare una clip MIDI vuota: doppio clic su uno slot vuoto di una traccia MIDI.
- Nell'editor MIDI (Vista Dettaglio) si disegnano le note: tasto B per la Modalità Disegno, oppure doppio clic nella griglia.
- Suonare con la tastiera del computer: tasto M attiva la Tastiera MIDI del computer (A S D F G H J K = note bianche, W E T Y U = nere, Z/X ottava giù/su, C/V velocity).
- Quantizzare (mettere a tempo) le note: Ctrl+U.
- Duplicare: Ctrl+D. Annulla: Ctrl+Z. Salva: Ctrl+S.
- Play/Stop: barra spaziatrice. Avviare una clip: clic sul triangolo nello slot.
- MIDI Tools (Live 12): nell'editor della clip ci sono Generatori (Rhythm, Seed, Shape, Stacks, Euclidean) e Trasformazioni (Arpeggiate, Connect, Ornament, Quantize, Recombine, Span, Strum, Time Warp...) per creare/modificare note.

## Strumenti di Ableton (virtuali)
- Drift: synth sottrattivo semplice e caldo, ottimo per iniziare (bassi, pad, lead).
- Wavetable: synth a tabelle d'onda, suoni moderni ed evolutivi.
- Operator: synth FM, bassi profondi, campane, suoni metallici.
- Analog: emulazione di synth analogico.
- Meld: synth a due motori, suoni particolari e texture.
- Drum Rack: contenitore di batteria, 16 pad, ogni pad un suono (kick, snare, hat...). Nel browser alla voce Drums trovi kit pronti.
- Simpler / Sampler: suonano un campione audio sulla tastiera.
- Collision, Tension, Electric: modellazione fisica (mallet, corde, piano elettrico).

## Effetti principali
- EQ Eight: equalizzatore (togliere bassi inutili, scolpire il suono).
- Compressor / Glue Compressor: controllano la dinamica; il sidechain si attiva nella sezione Sidechain del Compressor scegliendo come sorgente la traccia della cassa (effetto "pompa").
- Reverb / Hybrid Reverb: spazio e profondità. Delay / Echo: ripetizioni.
- Auto Filter: filtro con modulazione (filtri passa-basso/passa-alto, sweep).
- Saturator, Roar, Drum Buss: calore, distorsione, corpo alla batteria.
- Utility: volume, pan, mono, inversione di fase. Limiter: sul Main per alzare il volume finale senza distorcere.
- Si aggiungono trascinandoli dal browser (Effetti Audio) sulla traccia o nella Vista Dettaglio.

## Audio e Warp
- Le clip audio hanno il Warp: adatta il campione al tempo del brano. Modalità: Beats (batteria), Tones, Texture, Re-Pitch, Complex, Complex Pro.

## Automazione
- In Arrangiamento il tasto A mostra le linee di automazione: puoi disegnare come cambia un parametro (es. filtro che si apre).

## Esportare
- File > Esporta Audio/Video: Ctrl+Shift+R.

## Plugin esterni (VST)
- Si trovano nel Browser alla voce Plug-in; vanno attivati in Opzioni > Impostazioni > Plug-in (cartella VST3 / cartella personalizzata), poi "Ripeti la scansione".

## Magenta Studio 2.0 (plugin AI installato, dispositivo Max for Live, effetto MIDI)
- Si trova in Libreria Utente > Presets > MIDI Effects > Max MIDI Effect (oppure cerca "magenta" nel browser). Si trascina su una traccia MIDI.
- Lavora sulle clip MIDI della Vista Sessione. 5 strumenti: Generate (crea 4 battute da zero), Continue (continua una melodia o un beat), Drumify (crea una batteria che segue il ritmo di una clip), Groove (umanizza il timing della batteria), Interpolate (fonde due clip).
- Temperature: più alta = risultati più strani/creativi. Variations: quante varianti creare.
- Le clip generate vanno negli slot della traccia; per sentirle serve uno strumento (Drum Rack per la batteria, un synth per le melodie).
