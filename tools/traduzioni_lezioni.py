"""Traduzioni delle lezioni (inglese e tedesco). Ogni passo: (testo, spiega, bolla, se_non_vedo). None = non cambiare."""
import json, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lezioni", "i18n")

def P(t, s="", b=None, nv=None):
    return {"testo": t, "spiega": s, "bolla": b, "se_non_vedo": nv}

NEWSET_EN = [P("Open the File menu", "Let's start from a clean project, so you always know where things are.", "Click File"),
             P("Click «New Live Set»", "If Ableton asks to save the old project, choose «No» (or «Yes» if you need it).", "New Live Set", "First open the File menu at the top left.")]
NEWSET_DE = [P("Öffne das Menü Datei", "Wir starten mit einem leeren Projekt, damit du immer weißt, wo alles ist.", "Klicke auf Datei"),
             P("Klicke auf «Neues Live-Set»", "Wenn Ableton fragt, ob das alte Projekt gespeichert werden soll, wähle «Nein» (oder «Ja», wenn du es brauchst).", "Neues Live-Set", "Öffne zuerst das Menü Datei oben links.")]
ALL_EN = P("Click «All» in the Browser", "So the search looks through the whole library.", "Click All")
ALL_DE = P("Klicke im Browser auf «Alle»", "So durchsucht die Suche die ganze Library.", "Klicke auf Alle")
STOP_EN = P("Stop everything", "", "Stop")
STOP_DE = P("Alles stoppen", "", "Stopp")

L = {}
L["00_tour.json"] = {
 "en": {"titolo": "1 · Get to know Ableton in 2 minutes", "descrizione": "A guided tour of the screen: what each area does. You don't create anything, just look and press Next.",
        "fine": "Tour complete! Now you know the main areas. Try lesson 2 to make your first beat.",
        "passi": [P("This is the Transport bar", "Here you control the song tempo, start and stop the music, and record."),
                  P("Tempo (BPM)", "The song speed in beats per minute. House/minimal is usually 120–126. Change it by dragging up/down with the mouse or double-clicking and typing the number."),
                  P("Metronome", "Turns on the «tick tock» that marks the beats: useful when you play or record."),
                  P("Play and Stop", "Start and stop everything. Shortcut: the space bar."),
                  P("The Browser", "Your warehouse: sounds, drums, instruments, effects, plug-ins and samples. From here you drag things onto tracks."),
                  P("Browser categories", "Drums = drum kits · Instruments = synths and samplers · Audio Effects = reverb, delay, filters… · Plug-Ins = external plug-ins (VST)."),
                  P("Session View", "Each column is a track. The boxes (slots) hold clips: pieces of music that loop. This is where you try ideas."),
                  P("A slot", "Double-click an empty slot on a MIDI track = new clip to write notes in."),
                  P("The track mixer", "Volume, pan (left/right), sends to effects, and the buttons: number = on/off, S = solo, circle = record arm."),
                  P("Detail View", "At the bottom you see the instruments and effects of the selected track, or the clip's notes. Shift+Tab switches between them."),
                  P("The Info View (bottom left)", "Golden tip: hover over anything and Ableton explains what it is right there."),
                  P("Computer MIDI Keyboard", "When on, you can play instruments with your PC keyboard (A S D F G H J K). Shortcut: M.")]},
 "de": {"titolo": "1 · Ableton in 2 Minuten kennenlernen", "descrizione": "Eine geführte Tour über den Bildschirm: was jeder Bereich macht. Du erstellst nichts, schaust nur und drückst Weiter.",
        "fine": "Tour beendet! Jetzt kennst du die wichtigsten Bereiche. Probier Lektion 2 für deinen ersten Beat.",
        "passi": [P("Das ist die Transportleiste", "Hier steuerst du das Tempo, startest und stoppst die Musik und nimmst auf."),
                  P("Tempo (BPM)", "Die Geschwindigkeit des Songs in Schlägen pro Minute. House/Minimal meist 120–126. Ändern: mit der Maus hoch/runter ziehen oder doppelklicken und die Zahl eingeben."),
                  P("Metronom", "Schaltet das «Ticken» ein, das die Schläge anzeigt: nützlich beim Spielen oder Aufnehmen."),
                  P("Play und Stopp", "Starten und stoppen alles. Kurzbefehl: Leertaste."),
                  P("Der Browser", "Dein Lager: Sounds, Drums, Instrumente, Effekte, Plug-ins und Samples. Von hier ziehst du alles auf die Spuren."),
                  P("Die Kategorien des Browsers", "Drums = Schlagzeug-Kits · Instrumente = Synths und Sampler · Audio-Effekte = Hall, Delay, Filter… · Plug-ins = externe Plug-ins (VST)."),
                  P("Die Session-Ansicht", "Jede Spalte ist eine Spur. Die Kästchen (Slots) enthalten Clips: Musikstücke, die im Loop laufen. Hier probierst du Ideen aus."),
                  P("Ein Slot", "Doppelklick auf einen leeren Slot einer MIDI-Spur = neuer Clip zum Schreiben von Noten."),
                  P("Der Spur-Mixer", "Lautstärke, Pan (links/rechts), Sends zu den Effekten und die Tasten: Zahl = an/aus, S = Solo, Kreis = Aufnahmebereitschaft."),
                  P("Die Detailansicht", "Unten siehst du Instrumente und Effekte der ausgewählten Spur oder die Noten des Clips. Shift+Tab wechselt zwischen beiden."),
                  P("Die Info-Ansicht (unten links)", "Goldener Tipp: fahre mit der Maus über irgendetwas und Ableton erklärt dir dort, was es ist."),
                  P("Computer-MIDI-Keyboard", "Eingeschaltet spielst du Instrumente mit der PC-Tastatur (A S D F G H J K). Kurzbefehl: M.")]}}

L["01_primo_beat.json"] = {
 "en": {"titolo": "2 · Your first beat (Drum Rack)", "descrizione": "Load a drum kit, create a clip and draw kick, snare and hi-hat. At the end the beat plays in a loop.",
        "fine": "You made your first beat! Next step: lesson 3 with the Drift synth.", "bolla_alt": "Click «No» to not save (or «Yes» if you need it)",
        "passi": NEWSET_EN + [
            P("Open the Drums category", "Ready-made drum kits are here.", "Click Drums"),
            P("Drag a kit onto track 1-MIDI", "Hold the mouse on the kit and drag it onto the name of track 1-MIDI. You can also double-click the kit: it loads onto the selected track. Click a kit once to preview it.", "Drag this kit onto track 1 (or double-click)", "Open the Drums category in the Browser on the left."),
            P("Listen to the kit sounds", "This is the Drum Rack: each square (pad) is a sound. Click the pads to hear them: Kick, Snare, Clap, Hihat."),
            P("Double-click the first slot of track 1", "You create an empty 1-bar MIDI clip to write the rhythm in.", "Double-click here: new clip"),
            P("Turn on Draw Mode", "With the pencil every click in the grid adds a note; clicking an existing note removes it.", "Click the pencil (B key)"),
            P("Draw the kick on the 4 beats", "Find the row called Kick: if you can't see it, scroll with the mouse wheel over the names on the left. If the editor is small, drag up the line that separates it from the top part. Click the first box of each beat: 1, 1.2, 1.3, 1.4 (the stronger vertical lines). It's the classic house «four on the floor». Then press Next.", "In the «Kick» row click the 4 beats"),
            P("Add snare or clap on 2 and 4", "In the Snare (or Clap) row click the second and fourth beat (1.2 and 1.4). Then Next.", "Snare/Clap row: beats 2 and 4"),
            P("Add the off-beat hi-hat", "In the Hihat row click halfway between the beats (the boxes in the middle, right after each kick). It gives the groove. Then Next.", "Hihat row: between the beats"),
            P("Start the clip", "The little triangle on the left of the clip launches it. It loops until you stop it.", "Click the little triangle ▶"),
            P("Listen and adjust", "While it plays you can add or remove notes with the pencil: you hear the change immediately. When you like it press Next."),
            P("Stop everything", "Stop stops the music.", "Stop (or space bar)")]},
 "de": {"titolo": "2 · Dein erster Beat (Drum Rack)", "descrizione": "Du lädst ein Drum-Kit, erstellst einen Clip und zeichnest Kick, Snare und Hi-Hat. Am Ende läuft der Beat im Loop.",
        "fine": "Du hast deinen ersten Beat gemacht! Nächster Schritt: Lektion 3 mit dem Synth Drift.", "bolla_alt": "Klicke «Nein», um nicht zu speichern (oder «Ja», wenn du es brauchst)",
        "passi": NEWSET_DE + [
            P("Öffne die Kategorie Drums", "Hier sind fertige Drum-Kits.", "Klicke auf Drums"),
            P("Zieh ein Kit auf die Spur 1-MIDI", "Halte die Maus auf dem Kit gedrückt und zieh es auf den Namen der Spur 1-MIDI. Du kannst auch doppelt auf das Kit klicken: es wird auf die ausgewählte Spur geladen. Ein Klick auf ein Kit spielt eine Vorschau.", "Zieh dieses Kit auf Spur 1 (oder Doppelklick)", "Öffne die Kategorie Drums im Browser links."),
            P("Hör dir die Sounds des Kits an", "Das ist das Drum Rack: jedes Quadrat (Pad) ist ein Sound. Klicke auf die Pads, um sie zu hören: Kick, Snare, Clap, Hihat."),
            P("Doppelklick auf den ersten Slot von Spur 1", "Du erstellst einen leeren MIDI-Clip mit 1 Takt für den Rhythmus.", "Doppelklick hier: neuer Clip"),
            P("Schalte den Zeichenmodus ein", "Mit dem Stift fügt jeder Klick ins Raster eine Note hinzu; ein Klick auf eine Note entfernt sie.", "Klicke auf den Stift (Taste B)"),
            P("Zeichne die Kick auf die 4 Schläge", "Such die Zeile Kick: wenn du sie nicht siehst, scrolle mit dem Mausrad über die Namen links. Wenn der Editor klein ist, zieh die Trennlinie nach oben. Klicke auf das erste Kästchen jedes Schlags: 1, 1.2, 1.3, 1.4 (die stärkeren senkrechten Linien). Das ist der klassische House-«Four on the Floor». Dann Weiter.", "In der Zeile «Kick» die 4 Schläge klicken"),
            P("Snare oder Clap auf 2 und 4", "In der Zeile Snare (oder Clap) auf den zweiten und vierten Schlag klicken (1.2 und 1.4). Dann Weiter.", "Zeile Snare/Clap: Schläge 2 und 4"),
            P("Offbeat-Hi-Hat hinzufügen", "In der Zeile Hihat in die Mitte zwischen die Schläge klicken (die Kästchen direkt nach jeder Kick). Das gibt den Groove. Dann Weiter.", "Zeile Hihat: zwischen den Schlägen"),
            P("Starte den Clip", "Das kleine Dreieck links am Clip startet ihn. Er läuft im Loop, bis du ihn stoppst.", "Klicke auf das kleine Dreieck ▶"),
            P("Anhören und anpassen", "Während er läuft, kannst du mit dem Stift Noten hinzufügen oder entfernen: du hörst es sofort. Wenn es dir gefällt, drücke Weiter."),
            P("Alles stoppen", "Stopp hält die Musik an.", "Stopp (oder Leertaste)")]}}

L["02_synth_drift.json"] = {
 "en": {"titolo": "3 · Your first synth: Drift (bass and melodies)", "descrizione": "Load the Drift synth on track 2, play it with the computer keyboard and write a bassline.",
        "fine": "Great! You played and wrote with a synth. In lesson 4 the Magenta AI creates rhythms for you.",
        "passi": [P("Select track 2", "The instrument will go on the selected track.", "Click the name of track 2"), ALL_EN,
                  P("Click the Browser search", "Search is the fastest way to find anything (shortcut Ctrl+F). Type Drift.", "Click here and type: Drift"),
                  P("Drag Drift onto track 2", "Drift is a simple, warm synth, perfect for basses and pads.", "Drag Drift onto track 2 (or double-click)"),
                  P("Turn on the Computer MIDI Keyboard", "This turns your PC keyboard into a piano.", "Turn on (M key)"),
                  P("Arm track 2", "An «armed» track receives the notes you play. Usually it arms itself when you select it.", "Arm the track (circle)"),
                  P("Play with your PC keyboard", "Press A S D F G H J K: these are the white keys. W E T Y U are the black keys. Z goes down an octave (for basses press Z twice), X goes up. Try it! Then Next."),
                  P("Turn the knobs and hear what changes", "The filter section (Freq) makes the sound darker or brighter. The envelope (Attack/Decay/Sustain/Release) decides how the sound starts and ends. Hover over a knob and read the Info View at the bottom left."),
                  P("Create a clip on track 2", "Here you'll write the bassline.", "Double-click: new clip"),
                  P("Draw some notes", "Higher = higher note. For a house bass try short notes on the off-beat (between the beats). To lengthen a note drag its right edge. Then Next.", "With the pencil click in the grid"),
                  P("Launch scene 1", "The scene launcher starts all the clips in that row together.", "Launch the scene: drums and bass play together"),
                  STOP_EN]},
 "de": {"titolo": "3 · Dein erster Synth: Drift (Bass und Melodien)", "descrizione": "Du lädst den Synth Drift auf Spur 2, spielst ihn mit der Computertastatur und schreibst eine Bassline.",
        "fine": "Super! Du hast mit einem Synth gespielt und geschrieben. In Lektion 4 erstellt die Magenta-KI Rhythmen für dich.",
        "passi": [P("Wähle Spur 2", "Das Instrument kommt auf die ausgewählte Spur.", "Klicke auf den Namen von Spur 2"), ALL_DE,
                  P("Klicke in die Browser-Suche", "Die Suche ist der schnellste Weg, alles zu finden (Kurzbefehl Strg+F). Tippe Drift.", "Hier klicken und Drift tippen"),
                  P("Zieh Drift auf Spur 2", "Drift ist ein einfacher, warmer Synth, perfekt für Bässe und Pads.", "Zieh Drift auf Spur 2 (oder Doppelklick)"),
                  P("Schalte das Computer-MIDI-Keyboard ein", "So wird deine PC-Tastatur zum Klavier.", "Einschalten (Taste M)"),
                  P("Mach Spur 2 aufnahmebereit", "Eine aufnahmebereite Spur empfängt die Noten, die du spielst. Meist passiert das automatisch, wenn du sie auswählst.", "Aufnahmebereit (Kreis)"),
                  P("Spiel mit der PC-Tastatur", "Drücke A S D F G H J K: das sind die weißen Tasten. W E T Z U sind die schwarzen. Y/Z senkt um eine Oktave (für Bässe zweimal), X erhöht. Probier's! Dann Weiter."),
                  P("Dreh an den Reglern und hör, was sich ändert", "Der Filter (Freq) macht den Klang dunkler oder heller. Die Hüllkurve (Attack/Decay/Sustain/Release) bestimmt, wie der Klang beginnt und endet. Fahre mit der Maus über einen Regler und lies die Info-Ansicht unten links."),
                  P("Erstelle einen Clip auf Spur 2", "Hier schreibst du die Bassline.", "Doppelklick: neuer Clip"),
                  P("Zeichne ein paar Noten", "Höher = höhere Note. Für einen House-Bass probier kurze Noten auf dem Offbeat. Zum Verlängern den rechten Rand der Note ziehen. Dann Weiter.", "Mit dem Stift ins Raster klicken"),
                  P("Starte Szene 1", "Der Szenen-Starter startet alle Clips dieser Zeile zusammen.", "Szene starten: Drums und Bass spielen zusammen"),
                  STOP_DE]}}

L["03_magenta.json"] = {
 "en": {"titolo": "4 · Magenta Studio: AI creates rhythms for you", "descrizione": "Use the Magenta Studio AI plug-in to generate 8 drum variations on track 1. You need the drums from lesson 2 on track 1.",
        "fine": "Done! You used AI to create rhythms. Now try mixing your ideas with its ideas.",
        "passi": [P("Select track 2", "Magenta goes on a MIDI track; then it sends the clips it creates to the drum track.", "Click the name of track 2"), ALL_EN,
                  P("Search for Magenta in the Browser", "", "Click here and type: magenta"),
                  P("Drag Magenta Studio onto track 2", "Loading takes a few seconds: it's a whole app inside Ableton.", "Drag (or double-click)"),
                  P("Choose the GENERATE tool", "GENERATE creates 4-bar phrases from scratch, without needing anything.", "Click GENERATE"),
                  P("Choose the type: Drums", "Drums = drum rhythms. Melody = melodies (for a synth).", "Click Drums"),
                  P("Choose where to put the clips: the drum track", "Open the menu and choose track 1 with the drum kit. Then Next.", "Choose Track → track 1 (the kit)"),
                  P("Choose the starting slot", "Clips will be placed starting from this slot. Choose Slot 2 so your beat in slot 1 stays untouched. Then Next.", "Choose Clip → Slot 2"),
                  P("Variations and Temperature", "Variations = how many variants it creates (8 = slots 2 to 9). Temperature = creativity: 1.0 normal, higher = stranger and more surprising. Then Next."),
                  P("Press Generate!", "The AI works for a few seconds and fills the slots of track 1 with clips called «1/8 GENERATE», «2/8 GENERATE»…", "Generate"),
                  P("Listen to the first variation", "Launch them one at a time and keep the ones you like. You can delete the others (select them and press Delete).", "Click the little triangle ▶"),
                  P("Magenta's other tools", "CONTINUE = continues your beat or melody · DRUMIFY = creates drums that follow a clip's rhythm · GROOVE = makes drums more human · INTERPOLATE = blends two clips. They all work like GENERATE: choose track and clip, then the button."),
                  STOP_EN]},
 "de": {"titolo": "4 · Magenta Studio: die KI erstellt Rhythmen für dich", "descrizione": "Du nutzt das KI-Plug-in Magenta Studio, um 8 Drum-Varianten auf Spur 1 zu erzeugen. Du brauchst die Drums aus Lektion 2 auf Spur 1.",
        "fine": "Fertig! Du hast mit KI Rhythmen erstellt. Jetzt misch deine Ideen mit ihren.",
        "passi": [P("Wähle Spur 2", "Magenta kommt auf eine MIDI-Spur und schickt die erzeugten Clips dann an die Drum-Spur.", "Klicke auf den Namen von Spur 2"), ALL_DE,
                  P("Suche Magenta im Browser", "", "Hier klicken und magenta tippen"),
                  P("Zieh Magenta Studio auf Spur 2", "Das Laden dauert ein paar Sekunden: es ist eine ganze App in Ableton.", "Ziehen (oder Doppelklick)"),
                  P("Wähle das Werkzeug GENERATE", "GENERATE erzeugt 4-taktige Phrasen aus dem Nichts.", "Klicke auf GENERATE"),
                  P("Wähle den Typ: Drums", "Drums = Schlagzeug-Rhythmen. Melody = Melodien (für einen Synth).", "Klicke auf Drums"),
                  P("Wähle, wohin die Clips kommen: die Drum-Spur", "Öffne das Menü und wähle Spur 1 mit dem Drum-Kit. Dann Weiter.", "Choose Track → Spur 1 (das Kit)"),
                  P("Wähle den Start-Slot", "Die Clips werden ab diesem Slot eingefügt. Wähle Slot 2, damit dein Beat in Slot 1 bleibt. Dann Weiter.", "Choose Clip → Slot 2"),
                  P("Variations und Temperature", "Variations = wie viele Varianten (8 = Slots 2 bis 9). Temperature = Kreativität: 1.0 normal, höher = verrückter und überraschender. Dann Weiter."),
                  P("Drücke Generate!", "Die KI arbeitet ein paar Sekunden und füllt die Slots von Spur 1 mit Clips namens «1/8 GENERATE», «2/8 GENERATE»…", "Generate"),
                  P("Hör dir die erste Variante an", "Starte sie einzeln und behalte die, die dir gefallen. Die anderen kannst du löschen (auswählen und Entf drücken).", "Klicke auf das kleine Dreieck ▶"),
                  P("Die anderen Magenta-Werkzeuge", "CONTINUE = setzt deinen Beat oder deine Melodie fort · DRUMIFY = erzeugt Drums, die dem Rhythmus eines Clips folgen · GROOVE = macht Drums menschlicher · INTERPOLATE = verschmilzt zwei Clips. Alle funktionieren wie GENERATE."),
                  STOP_DE]}}

L["04_effetti.json"] = {
 "en": {"titolo": "5 · Effects: filter and reverb", "descrizione": "Add an Auto Filter to the drums and send some sound to the reverb with the sends.", "fine": "Now you know how to use effects and sends!",
        "passi": [P("Select track 1", "The effect will go on this track.", "Click the name of track 1"), ALL_EN,
                  P("Search for Auto Filter", "", "Click here and type: auto filter"),
                  P("Drag Auto Filter onto track 1", "Effects line up after the instrument, from left to right.", "Drag onto track 1 (or double-click)"),
                  P("Start the beat", "So you hear the effect while you adjust it.", "Launch the clip"),
                  P("Move the filter frequency", "Drag the big frequency knob up and down: lower makes the sound dark and distant, higher brings it back. It's the classic trick for breaks. Then Next."),
                  P("Send the drums to the reverb", "Send A sends part of the sound to the A-Reverb track. The higher it is, the more the drums sound «in a big room». Less is more! Then Next.", "Drag send A up"),
                  P("The actual reverb", "Here's the shared reverb: all tracks can send sound to it with their send A.", "Return track A-Reverb"), STOP_EN]},
 "de": {"titolo": "5 · Effekte: Filter und Hall", "descrizione": "Du fügst den Drums einen Auto Filter hinzu und schickst mit den Sends etwas Sound zum Hall.", "fine": "Jetzt kannst du Effekte und Sends benutzen!",
        "passi": [P("Wähle Spur 1", "Der Effekt kommt auf diese Spur.", "Klicke auf den Namen von Spur 1"), ALL_DE,
                  P("Suche Auto Filter", "", "Hier klicken und auto filter tippen"),
                  P("Zieh Auto Filter auf Spur 1", "Effekte reihen sich nach dem Instrument auf, von links nach rechts.", "Auf Spur 1 ziehen (oder Doppelklick)"),
                  P("Starte den Beat", "So hörst du den Effekt, während du ihn einstellst.", "Clip starten"),
                  P("Beweg die Filterfrequenz", "Zieh den großen Frequenzregler hoch und runter: tiefer klingt dunkel und fern, höher wieder voll. Der klassische Trick für Breaks. Dann Weiter."),
                  P("Schick die Drums zum Hall", "Send A schickt einen Teil des Sounds zur Spur A-Reverb. Je höher, desto mehr klingen die Drums «in einem großen Raum». Weniger ist mehr! Dann Weiter.", "Send A nach oben ziehen"),
                  P("Der eigentliche Hall", "Hier ist der gemeinsame Hall: alle Spuren können mit ihrem Send A Sound dorthin schicken.", "Return-Spur A-Reverb"), STOP_DE]}}

L["05_mixer.json"] = {
 "en": {"titolo": "6 · The mixer: volume, pan, solo, mute", "descrizione": "Learn the mixer controls to balance your tracks.", "fine": "Mixer learned!",
        "passi": [P("Track volume", "Drag up or down to raise or lower it. The number shows dB: 0 dB is the clean maximum, above it you risk distortion."),
                  P("Pan", "Moves the sound left or right in the stereo field. Double-click to center it."),
                  P("On/off (mute)", "The numbered button is the Track Activator: off = track muted. Click again to turn it back on.", "Try clicking: the track turns off"),
                  P("Solo", "S = hear only this track. Useful to work on one sound at a time."),
                  P("Record arm", "The circle gets the track ready to record (notes from the keyboard or audio)."),
                  P("The Main track", "It's the final output: everything goes through here. Keep an eye on the meter so it doesn't hit red.")]},
 "de": {"titolo": "6 · Der Mixer: Lautstärke, Pan, Solo, Mute", "descrizione": "Du lernst die Mixer-Regler, um deine Spuren auszubalancieren.", "fine": "Mixer gelernt!",
        "passi": [P("Spurlautstärke", "Nach oben oder unten ziehen. Die Zahl zeigt dB: 0 dB ist das saubere Maximum, darüber kann es verzerren."),
                  P("Pan", "Verschiebt den Sound im Stereobild nach links oder rechts. Doppelklick zentriert ihn."),
                  P("An/aus (Mute)", "Die Taste mit der Zahl ist der Spur-Aktivator: aus = Spur stumm. Nochmal klicken zum Einschalten.", "Probier's: die Spur geht aus"),
                  P("Solo", "S = nur diese Spur hören. Praktisch, um an einem Sound zu arbeiten."),
                  P("Aufnahmebereitschaft", "Der Kreis bereitet die Spur auf die Aufnahme vor (Noten oder Audio)."),
                  P("Die Main-Spur", "Der finale Ausgang: alles läuft hier durch. Achte darauf, dass die Anzeige nicht ins Rote geht.")]}}

L["06_arrangiamento.json"] = {
 "en": {"titolo": "7 · From Session to Arrangement", "descrizione": "Switch to Arrangement View, where ideas become a complete song from start to finish.", "fine": "Now you know how to turn ideas into a song!",
        "passi": [P("Press the Tab key", "First click once on an empty area of Ableton, then press Tab: you switch to Arrangement View."),
                  P("This is Arrangement View", "Time flows from left to right, like a video. Each row is a track (the same as in Session)."),
                  P("Record the Session into the Arrangement", "The easiest way: turn on this button, go back to Session (Tab) and launch clips/scenes like a performance. Ableton writes everything into the timeline.", "Arrangement Record"),
                  P("Automation Mode", "Shows automation lines: you draw how a parameter changes over time (e.g. a filter slowly opening). Shortcut: A."),
                  P("Arrangement Loop", "Repeats a section of the song while you work on it."),
                  P("Go back to Session with Tab", "Press Tab again.")]},
 "de": {"titolo": "7 · Von der Session zum Arrangement", "descrizione": "Du wechselst in die Arrangement-Ansicht, wo aus Ideen ein kompletter Song wird.", "fine": "Jetzt weißt du, wie aus Ideen ein Song wird!",
        "passi": [P("Drücke die Tab-Taste", "Klicke zuerst einmal auf eine leere Stelle in Ableton, dann Tab: du wechselst in die Arrangement-Ansicht."),
                  P("Das ist die Arrangement-Ansicht", "Die Zeit läuft von links nach rechts, wie ein Video. Jede Zeile ist eine Spur (dieselben wie in der Session)."),
                  P("Session ins Arrangement aufnehmen", "Am einfachsten: diese Taste einschalten, zurück zur Session (Tab) und Clips/Szenen wie bei einer Performance starten. Ableton schreibt alles in die Zeitleiste.", "Arrangement-Aufnahme"),
                  P("Automationsmodus", "Zeigt die Automationslinien: du zeichnest, wie sich ein Parameter über die Zeit ändert (z. B. ein Filter, der sich langsam öffnet). Kurzbefehl: A."),
                  P("Arrangement-Loop", "Wiederholt einen Teil des Songs, während du daran arbeitest."),
                  P("Mit Tab zurück zur Session", "Drücke nochmal Tab.")]}}

L["07_salva_esporta.json"] = {
 "en": {"titolo": "8 · Save and export your track", "descrizione": "Save the project and export it as WAV/MP3 to listen to or play out.", "fine": "Track exported! You'll find it in the folder you chose.",
        "passi": [P("Open the File menu", "", "File"), P("Save Live Set As…", "Choose a folder and a name. From now on Ctrl+S is enough to save.", "Save Live Set As…"),
                  P("Choose name and folder, then Save", "When you've saved press Next."), P("Open the File menu again", "", "File"),
                  P("Export Audio/Video…", "Shortcut: Ctrl+Shift+R.", "Export Audio/Video…"),
                  P("Export settings", "Tracks: Main (the whole song). WAV 24-bit format for the best quality; you can also tick MP3. Then Export, choose folder and name. When you're done press Next.")]},
 "de": {"titolo": "8 · Track speichern und exportieren", "descrizione": "Du speicherst das Projekt und exportierst es als WAV/MP3 zum Anhören oder Auflegen.", "fine": "Track exportiert! Du findest ihn im gewählten Ordner.",
        "passi": [P("Öffne das Menü Datei", "", "Datei"), P("Live-Set speichern unter…", "Wähle einen Ordner und einen Namen. Danach reicht Strg+S zum Speichern.", "Live-Set speichern unter…"),
                  P("Name und Ordner wählen, dann Speichern", "Wenn du gespeichert hast, drücke Weiter."), P("Öffne nochmal das Menü Datei", "", "Datei"),
                  P("Audio/Video exportieren…", "Kurzbefehl: Strg+Shift+R.", "Audio/Video exportieren…"),
                  P("Export-Einstellungen", "Spuren: Main (der ganze Song). Format WAV 24 Bit für beste Qualität; du kannst auch MP3 anhaken. Dann Exportieren, Ordner und Namen wählen. Wenn du fertig bist, drücke Weiter.")]}}

if __name__ == "__main__":
    src = os.path.join(os.path.dirname(D))
    for nome, per in L.items():
        orig = json.load(open(os.path.join(src, nome), encoding="utf-8"))
        for lang, tr in per.items():
            assert len(tr["passi"]) == len(orig["passi"]), (nome, lang, len(tr["passi"]), len(orig["passi"]))
            os.makedirs(os.path.join(D, lang), exist_ok=True)
            with open(os.path.join(D, lang, nome), "w", encoding="utf-8") as f:
                json.dump(tr, f, ensure_ascii=False, indent=1)
    print("ok", sorted(L))
