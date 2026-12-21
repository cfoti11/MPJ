"""Lingue di MPJ. La lingua si sceglie da sola (lingua di Windows) e si può cambiare nelle Impostazioni."""
import ctypes

LINGUE = {"it": "Italiano", "en": "English", "de": "Deutsch", "es": "Español", "fr": "Français"}
NOMI_IN_INGLESE = {"it": "Italian", "en": "English", "de": "German", "es": "Spanish", "fr": "French"}
_lang = "en"


def rileva():
    try:
        lid = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        return {0x10: "it", 0x09: "en", 0x07: "de", 0x0A: "es", 0x0C: "fr"}.get(lid, "en")
    except Exception:
        return "en"


def imposta(codice):
    global _lang
    _lang = codice if codice in LINGUE else "en"


def lingua():
    return _lang


def T(key, **kw):
    d = S.get(key)
    if d is None:
        return key.format(**kw) if kw else key
    s = d.get(_lang) or d.get("en") or d.get("it") or key
    return s.format(**kw) if kw else s


def L(v):
    """Testo di una lezione: stringa (italiano) oppure {"it":..., "en":...}."""
    if isinstance(v, dict):
        return v.get(_lang) or v.get("en") or v.get("it") or ""
    return v or ""


S = {
 "cerco_ableton": {"it": "Cerco Ableton…", "en": "Looking for Ableton…", "de": "Suche Ableton…", "es": "Buscando Ableton…", "fr": "Recherche d'Ableton…"},
 "indietro": {"it": "◀ Indietro", "en": "◀ Back", "de": "◀ Zurück", "es": "◀ Atrás", "fr": "◀ Retour"},
 "ripeti": {"it": "⟳ Ripeti", "en": "⟳ Repeat", "de": "⟳ Wiederholen", "es": "⟳ Repetir", "fr": "⟳ Répéter"},
 "avanti": {"it": "Avanti ▶", "en": "Next ▶", "de": "Weiter ▶", "es": "Siguiente ▶", "fr": "Suivant ▶"},
 "salta": {"it": "Salta ▶", "en": "Skip ▶", "de": "Überspringen ▶", "es": "Saltar ▶", "fr": "Passer ▶"},
 "tab_lezioni": {"it": "Lezioni", "en": "Lessons", "de": "Lektionen", "es": "Lecciones", "fr": "Leçons"},
 "tab_chiedi": {"it": "Chiedi", "en": "Ask", "de": "Fragen", "es": "Preguntar", "fr": "Demander"},
 "tab_impostazioni": {"it": "Impostazioni", "en": "Settings", "de": "Einstellungen", "es": "Ajustes", "fr": "Réglages"},
 "inizia": {"it": "▶ Inizia la lezione", "en": "▶ Start lesson", "de": "▶ Lektion starten", "es": "▶ Empezar la lección", "fr": "▶ Commencer la leçon"},
 "chat_intro": {"it": "Chiedimi qualsiasi cosa su Ableton.<br>Esempi: <i>come metto un riverbero?</i> · <i>cos'è il sidechain?</i> · <i>come cambio il tempo?</i><br>Se si può fare con dei clic, ti illumino i tasti.",
                "en": "Ask me anything about Ableton.<br>Examples: <i>how do I add a reverb?</i> · <i>what is sidechain?</i> · <i>how do I change the tempo?</i><br>If it can be done with clicks, I'll light up the buttons for you.",
                "de": "Frag mich alles über Ableton.<br>Beispiele: <i>wie füge ich einen Hall hinzu?</i> · <i>was ist Sidechain?</i> · <i>wie ändere ich das Tempo?</i><br>Wenn es mit Klicks geht, leuchte ich dir die Tasten auf.",
                "es": "Pregúntame lo que quieras sobre Ableton.<br>Ejemplos: <i>¿cómo pongo una reverb?</i> · <i>¿qué es el sidechain?</i> · <i>¿cómo cambio el tempo?</i><br>Si se puede hacer con clics, te ilumino los botones.",
                "fr": "Demande-moi tout sur Ableton.<br>Exemples : <i>comment ajouter une reverb ?</i> · <i>c'est quoi le sidechain ?</i> · <i>comment changer le tempo ?</i><br>Si ça se fait en cliquant, j'éclaire les boutons pour toi."},
 "placeholder_domanda": {"it": "Scrivi la tua domanda e premi Invio…", "en": "Type your question and press Enter…", "de": "Frage eingeben und Enter drücken…", "es": "Escribe tu pregunta y pulsa Intro…", "fr": "Écris ta question et appuie sur Entrée…"},
 "chiedi": {"it": "Chiedi", "en": "Ask", "de": "Fragen", "es": "Preguntar", "fr": "Demander"},
 "guidami": {"it": "▶ Guidami coi tasti", "en": "▶ Guide me with the buttons", "de": "▶ Zeig es mir an den Tasten", "es": "▶ Guíame con los botones", "fr": "▶ Guide-moi avec les boutons"},
 "parla_con": {"it": "Parla con MPJ", "en": "Talk to MPJ", "de": "Mit MPJ sprechen", "es": "Habla con MPJ", "fr": "Parler à MPJ"},
 "voce_cb": {"it": "MPJ parla (voce di Windows)", "en": "MPJ speaks (Windows voice)", "de": "MPJ spricht (Windows-Stimme)", "es": "MPJ habla (voz de Windows)", "fr": "MPJ parle (voix de Windows)"},
 "lingua": {"it": "Lingua", "en": "Language", "de": "Sprache", "es": "Idioma", "fr": "Langue"},
 "lingua_riavvio": {"it": "La nuova lingua si applica riaprendo MPJ.", "en": "The new language applies when you reopen MPJ.", "de": "Die neue Sprache gilt nach dem Neustart von MPJ.", "es": "El nuevo idioma se aplica al volver a abrir MPJ.", "fr": "La nouvelle langue s'applique à la réouverture de MPJ."},
 "licenza": {"it": "<b>Licenza</b>", "en": "<b>License</b>", "de": "<b>Lizenz</b>", "es": "<b>Licencia</b>", "fr": "<b>Licence</b>"},
 "codice_licenza": {"it": "Codice di licenza MPJ Pro", "en": "MPJ Pro license code", "de": "MPJ-Pro-Lizenzcode", "es": "Código de licencia MPJ Pro", "fr": "Code de licence MPJ Pro"},
 "attiva": {"it": "Attiva", "en": "Activate", "de": "Aktivieren", "es": "Activar", "fr": "Activer"},
 "cervello": {"it": "<b>Cervello di MPJ</b>", "en": "<b>MPJ's brain</b>", "de": "<b>Gehirn von MPJ</b>", "es": "<b>Cerebro de MPJ</b>", "fr": "<b>Cerveau de MPJ</b>"},
 "cervello_gemini": {"it": "Gemini (gratis, online)", "en": "Gemini (free, online)", "de": "Gemini (kostenlos, online)", "es": "Gemini (gratis, online)", "fr": "Gemini (gratuit, en ligne)"},
 "cervello_claude": {"it": "Claude (a pagamento, il più preciso)", "en": "Claude (paid, most accurate)", "de": "Claude (kostenpflichtig, am genauesten)", "es": "Claude (de pago, el más preciso)", "fr": "Claude (payant, le plus précis)"},
 "cervello_ollama": {"it": "AI locale Ollama (offline, lenta)", "en": "Local AI Ollama (offline, slow)", "de": "Lokale KI Ollama (offline, langsam)", "es": "IA local Ollama (sin conexión, lenta)", "fr": "IA locale Ollama (hors ligne, lente)"},
 "salva_chiave": {"it": "Salva la chiave e prova", "en": "Save key and test", "de": "Schlüssel speichern und testen", "es": "Guardar la clave y probar", "fr": "Enregistrer la clé et tester"},
 "modello_locale": {"it": "Modello AI locale (Ollama):", "en": "Local AI model (Ollama):", "de": "Lokales KI-Modell (Ollama):", "es": "Modelo de IA local (Ollama):", "fr": "Modèle d'IA locale (Ollama) :"},
 "modello_locale_info": {"it": "qwen2.5:14b = più preciso (consigliato) · qwen2.5:7b = più veloce ma sbaglia di più", "en": "qwen2.5:14b = more accurate (recommended) · qwen2.5:7b = faster but makes more mistakes", "de": "qwen2.5:14b = genauer (empfohlen) · qwen2.5:7b = schneller, aber mehr Fehler", "es": "qwen2.5:14b = más preciso (recomendado) · qwen2.5:7b = más rápido pero falla más", "fr": "qwen2.5:14b = plus précis (recommandé) · qwen2.5:7b = plus rapide mais se trompe plus"},
 "telemetria_cb": {"it": "Invia segnalazioni anonime degli errori", "en": "Send anonymous error reports", "de": "Anonyme Fehlerberichte senden", "es": "Enviar informes de errores anónimos", "fr": "Envoyer des rapports d'erreurs anonymes"},
 "apri_dati": {"it": "Apri la cartella dei dati", "en": "Open data folder", "de": "Datenordner öffnen", "es": "Abrir la carpeta de datos", "fr": "Ouvrir le dossier des données"},
 "ricarica": {"it": "Ricarica lezioni", "en": "Reload lessons", "de": "Lektionen neu laden", "es": "Recargar lecciones", "fr": "Recharger les leçons"},
 "porta_ableton": {"it": "Porta Ableton in primo piano", "en": "Bring Ableton to the front", "de": "Ableton in den Vordergrund holen", "es": "Traer Ableton al frente", "fr": "Mettre Ableton au premier plan"},
 "versione": {"it": "versione", "en": "version", "de": "Version", "es": "versión", "fr": "version"},
 "n_passi": {"it": "{n} passi", "en": "{n} steps", "de": "{n} Schritte", "es": "{n} pasos", "fr": "{n} étapes"},
 "chiave_salvata_ph": {"it": "Chiave salvata ✓ (incollane una nuova per cambiarla)", "en": "Key saved ✓ (paste a new one to change it)", "de": "Schlüssel gespeichert ✓ (neuen einfügen, um ihn zu ändern)", "es": "Clave guardada ✓ (pega una nueva para cambiarla)", "fr": "Clé enregistrée ✓ (colle une nouvelle clé pour la changer)"},
 "chiave_gemini_ph": {"it": "Chiave API di Gemini (incollala qui)", "en": "Gemini API key (paste it here)", "de": "Gemini-API-Schlüssel (hier einfügen)", "es": "Clave API de Gemini (pégala aquí)", "fr": "Clé API Gemini (colle-la ici)"},
 "chiave_claude_ph": {"it": "Chiave API di Claude (sk-ant-…)", "en": "Claude API key (sk-ant-…)", "de": "Claude-API-Schlüssel (sk-ant-…)", "es": "Clave API de Claude (sk-ant-…)", "fr": "Clé API Claude (sk-ant-…)"},
 "aiuto_gemini": {"it": "Crea la chiave gratis su <a style='color:#00e5ff' href='https://aistudio.google.com/apikey'>aistudio.google.com/apikey</a> (accedi con Google → Create API key → copia). Viene salvata cifrata sul tuo PC. Nel piano gratuito Google può usare le richieste per migliorare i suoi modelli.",
                  "en": "Create a free key at <a style='color:#00e5ff' href='https://aistudio.google.com/apikey'>aistudio.google.com/apikey</a> (sign in with Google → Create API key → copy). It is stored encrypted on your PC. On the free plan Google may use requests to improve its models.",
                  "de": "Erstelle kostenlos einen Schlüssel auf <a style='color:#00e5ff' href='https://aistudio.google.com/apikey'>aistudio.google.com/apikey</a> (mit Google anmelden → Create API key → kopieren). Er wird verschlüsselt auf deinem PC gespeichert. Im kostenlosen Tarif kann Google Anfragen zur Verbesserung seiner Modelle nutzen.",
                  "es": "Crea una clave gratis en <a style='color:#00e5ff' href='https://aistudio.google.com/apikey'>aistudio.google.com/apikey</a> (inicia sesión con Google → Create API key → copiar). Se guarda cifrada en tu PC. En el plan gratuito Google puede usar las solicitudes para mejorar sus modelos.",
                  "fr": "Crée une clé gratuite sur <a style='color:#00e5ff' href='https://aistudio.google.com/apikey'>aistudio.google.com/apikey</a> (connexion Google → Create API key → copier). Elle est enregistrée chiffrée sur ton PC. Avec l'offre gratuite, Google peut utiliser les requêtes pour améliorer ses modèles."},
 "aiuto_claude": {"it": "La chiave si crea su <a style='color:#00e5ff' href='https://console.anthropic.com/'>console.anthropic.com</a> (API keys). Si paga a consumo, a parte rispetto all'abbonamento Claude. Viene salvata cifrata sul tuo PC.",
                  "en": "Create the key at <a style='color:#00e5ff' href='https://console.anthropic.com/'>console.anthropic.com</a> (API keys). Pay-as-you-go, separate from a Claude subscription. It is stored encrypted on your PC.",
                  "de": "Den Schlüssel erstellst du auf <a style='color:#00e5ff' href='https://console.anthropic.com/'>console.anthropic.com</a> (API keys). Abrechnung nach Verbrauch, getrennt vom Claude-Abo. Er wird verschlüsselt auf deinem PC gespeichert.",
                  "es": "La clave se crea en <a style='color:#00e5ff' href='https://console.anthropic.com/'>console.anthropic.com</a> (API keys). Se paga por uso, aparte de la suscripción de Claude. Se guarda cifrada en tu PC.",
                  "fr": "La clé se crée sur <a style='color:#00e5ff' href='https://console.anthropic.com/'>console.anthropic.com</a> (API keys). Paiement à l'usage, séparé de l'abonnement Claude. Elle est enregistrée chiffrée sur ton PC."},
 "chiave_ok": {"it": "✓ Chiave salvata.", "en": "✓ Key saved.", "de": "✓ Schlüssel gespeichert.", "es": "✓ Clave guardada.", "fr": "✓ Clé enregistrée."},
 "provo_chiave": {"it": "Provo la chiave…", "en": "Testing the key…", "de": "Teste den Schlüssel…", "es": "Probando la clave…", "fr": "Test de la clé…"},
 "incolla_chiave": {"it": "Incolla prima la chiave.", "en": "Paste the key first.", "de": "Füge zuerst den Schlüssel ein.", "es": "Pega primero la clave.", "fr": "Colle d'abord la clé."},
 "collegato_ok": {"it": "✓ {nome} collegato e funzionante ({modello}).", "en": "✓ {nome} connected and working ({modello}).", "de": "✓ {nome} verbunden und funktioniert ({modello}).", "es": "✓ {nome} conectado y funcionando ({modello}).", "fr": "✓ {nome} connecté et fonctionnel ({modello})."},
 "non_funziona": {"it": "✗ Non funziona: {err}", "en": "✗ Not working: {err}", "de": "✗ Funktioniert nicht: {err}", "es": "✗ No funciona: {err}", "fr": "✗ Ne fonctionne pas : {err}"},
 "serve_gemini_voce": {"it": "Per parlare con MPJ serve la chiave Gemini: Impostazioni → Cervello «Gemini» → incolla la chiave → Salva.", "en": "To talk to MPJ you need a Gemini key: Settings → Brain «Gemini» → paste the key → Save.", "de": "Um mit MPJ zu sprechen, brauchst du einen Gemini-Schlüssel: Einstellungen → Gehirn «Gemini» → Schlüssel einfügen → Speichern.", "es": "Para hablar con MPJ necesitas una clave de Gemini: Ajustes → Cerebro «Gemini» → pega la clave → Guardar.", "fr": "Pour parler à MPJ il faut une clé Gemini : Réglages → Cerveau « Gemini » → colle la clé → Enregistrer."},
 "ascolto": {"it": "Sto ascoltando… parla, mi fermo da solo quando smetti", "en": "Listening… speak, I'll stop when you stop", "de": "Ich höre zu… sprich, ich stoppe, wenn du aufhörst", "es": "Escuchando… habla, paro solo cuando termines", "fr": "J'écoute… parle, je m'arrête quand tu t'arrêtes"},
 "trascrivo": {"it": "Trascrivo quello che hai detto…", "en": "Transcribing what you said…", "de": "Schreibe auf, was du gesagt hast…", "es": "Transcribiendo lo que has dicho…", "fr": "Je transcris ce que tu as dit…"},
 "err_trascrizione": {"it": "Non sono riuscito a trascrivere: {err}", "en": "I couldn't transcribe: {err}", "de": "Konnte nicht transkribieren: {err}", "es": "No he podido transcribir: {err}", "fr": "Je n'ai pas pu transcrire : {err}"},
 "nessuna_parola": {"it": "Non ho capito nessuna parola, riprova.", "en": "I didn't catch any words, try again.", "de": "Ich habe kein Wort verstanden, versuch es nochmal.", "es": "No he entendido ninguna palabra, inténtalo de nuevo.", "fr": "Je n'ai compris aucun mot, réessaie."},
 "consenso_titolo": {"it": "Aiuta a migliorare MPJ", "en": "Help improve MPJ", "de": "Hilf, MPJ zu verbessern", "es": "Ayuda a mejorar MPJ", "fr": "Aide à améliorer MPJ"},
 "consenso_domanda": {"it": "Vuoi inviare segnalazioni anonime quando qualcosa non funziona?", "en": "Do you want to send anonymous reports when something doesn't work?", "de": "Möchtest du anonyme Berichte senden, wenn etwas nicht funktioniert?", "es": "¿Quieres enviar informes anónimos cuando algo no funcione?", "fr": "Veux-tu envoyer des rapports anonymes quand quelque chose ne marche pas ?"},
 "consenso_dettagli": {"it": "Vengono inviati solo: tipo di errore, lezione e passo, versione di MPJ, Windows e Ableton, e un numero casuale che non ti identifica.\n\nNon vengono MAI inviati screenshot, domande scritte o dette, nomi di progetti o file.\n\nPuoi cambiare idea quando vuoi nelle Impostazioni.",
                       "en": "Only this is sent: error type, lesson and step, MPJ, Windows and Ableton version, and a random number that doesn't identify you.\n\nScreenshots, typed or spoken questions, project or file names are NEVER sent.\n\nYou can change your mind any time in Settings.",
                       "de": "Gesendet werden nur: Fehlertyp, Lektion und Schritt, Version von MPJ, Windows und Ableton sowie eine Zufallszahl, die dich nicht identifiziert.\n\nNIEMALS gesendet werden Screenshots, geschriebene oder gesprochene Fragen, Projekt- oder Dateinamen.\n\nDu kannst es jederzeit in den Einstellungen ändern.",
                       "es": "Solo se envía: tipo de error, lección y paso, versión de MPJ, Windows y Ableton, y un número aleatorio que no te identifica.\n\nNUNCA se envían capturas de pantalla, preguntas escritas o habladas, nombres de proyectos o archivos.\n\nPuedes cambiar de opinión cuando quieras en Ajustes.",
                       "fr": "Seuls sont envoyés : le type d'erreur, la leçon et l'étape, la version de MPJ, Windows et Ableton, et un numéro aléatoire qui ne t'identifie pas.\n\nJAMAIS de captures d'écran, de questions écrites ou dites, de noms de projets ou de fichiers.\n\nTu peux changer d'avis à tout moment dans les Réglages."},
 "si_aiuto": {"it": "Sì, aiuto", "en": "Yes, I'll help", "de": "Ja, gerne", "es": "Sí, ayudo", "fr": "Oui, j'aide"},
 "no_grazie": {"it": "No, grazie", "en": "No, thanks", "de": "Nein, danke", "es": "No, gracias", "fr": "Non, merci"},
 "ciao": {"it": "Ciao, sono MPJ.", "en": "Hi, I'm MPJ.", "de": "Hallo, ich bin MPJ.", "es": "Hola, soy MPJ.", "fr": "Salut, je suis MPJ."},
 "ai_controllo": {"it": "AI: controllo…", "en": "AI: checking…", "de": "KI: prüfe…", "es": "IA: comprobando…", "fr": "IA : vérification…"},
 "ai_non_usata": {"it": "AI locale non usata", "en": "Local AI not used", "de": "Lokale KI nicht verwendet", "es": "IA local no usada", "fr": "IA locale non utilisée"},
 "ai_avvio": {"it": "AI: avvio Ollama…", "en": "AI: starting Ollama…", "de": "KI: starte Ollama…", "es": "IA: iniciando Ollama…", "fr": "IA : démarrage d'Ollama…"},
 "ai_non_parte": {"it": "AI: Ollama non parte (lezioni e risposte rapide funzionano lo stesso)", "en": "AI: Ollama won't start (lessons still work)", "de": "KI: Ollama startet nicht (Lektionen funktionieren trotzdem)", "es": "IA: Ollama no arranca (las lecciones funcionan igual)", "fr": "IA : Ollama ne démarre pas (les leçons marchent quand même)"},
 "ai_prepara": {"it": "AI: si sta preparando ({m})…", "en": "AI: getting ready ({m})…", "de": "KI: wird vorbereitet ({m})…", "es": "IA: preparándose ({m})…", "fr": "IA : préparation ({m})…"},
 "ai_pronta": {"it": "AI: pronta ({m})", "en": "AI: ready ({m})", "de": "KI: bereit ({m})", "es": "IA: lista ({m})", "fr": "IA : prête ({m})"},
 "ai_non_risponde": {"it": "AI: Ollama non risponde", "en": "AI: Ollama not responding", "de": "KI: Ollama antwortet nicht", "es": "IA: Ollama no responde", "fr": "IA : Ollama ne répond pas"},
 "pro_titolo": {"it": "{cosa} fa parte di MPJ Pro.", "en": "{cosa} is part of MPJ Pro.", "de": "{cosa} gehört zu MPJ Pro.", "es": "{cosa} forma parte de MPJ Pro.", "fr": "{cosa} fait partie de MPJ Pro."},
 "pro_dettagli": {"it": "Con MPJ Pro hai tutte le lezioni, l'AI online che guarda lo schermo e la voce.\nSe hai un codice di licenza, inseriscilo nelle Impostazioni.", "en": "MPJ Pro gives you all lessons, the online AI that looks at your screen, and voice.\nIf you have a license code, enter it in Settings.", "de": "Mit MPJ Pro bekommst du alle Lektionen, die Online-KI, die deinen Bildschirm sieht, und die Sprachsteuerung.\nWenn du einen Lizenzcode hast, gib ihn in den Einstellungen ein.", "es": "Con MPJ Pro tienes todas las lecciones, la IA online que mira la pantalla y la voz.\nSi tienes un código de licencia, introdúcelo en Ajustes.", "fr": "Avec MPJ Pro tu as toutes les leçons, l'IA en ligne qui regarde l'écran et la voix.\nSi tu as un code de licence, saisis-le dans les Réglages."},
 "inserisci_codice": {"it": "Inserisci il codice", "en": "Enter code", "de": "Code eingeben", "es": "Introducir código", "fr": "Saisir le code"},
 "scopri_pro": {"it": "Scopri MPJ Pro", "en": "Discover MPJ Pro", "de": "MPJ Pro entdecken", "es": "Descubre MPJ Pro", "fr": "Découvrir MPJ Pro"},
 "chiudi": {"it": "Chiudi", "en": "Close", "de": "Schließen", "es": "Cerrar", "fr": "Fermer"},
 "questa_lezione": {"it": "Questa lezione", "en": "This lesson", "de": "Diese Lektion", "es": "Esta lección", "fr": "Cette leçon"},
 "la_voce": {"it": "La voce", "en": "Voice", "de": "Die Sprachsteuerung", "es": "La voz", "fr": "La voix"},
 "lezione_completata": {"it": "Lezione completata. Bravissima!", "en": "Lesson complete. Well done!", "de": "Lektion abgeschlossen. Super!", "es": "Lección completada. ¡Muy bien!", "fr": "Leçon terminée. Bravo !"},
 "passo_di": {"it": "passo {i} di {n}", "en": "step {i} of {n}", "de": "Schritt {i} von {n}", "es": "paso {i} de {n}", "fr": "étape {i} sur {n}"},
 "ableton_non_trovato": {"it": "Ableton non trovato: aprilo e io lo trovo da solo.", "en": "Ableton not found: open it and I'll find it.", "de": "Ableton nicht gefunden: öffne es, ich finde es dann.", "es": "Ableton no encontrado: ábrelo y lo encuentro solo.", "fr": "Ableton introuvable : ouvre-le et je le trouverai."},
 "ableton_collegato": {"it": "Ableton collegato", "en": "Ableton connected", "de": "Ableton verbunden", "es": "Ableton conectado", "fr": "Ableton connecté"},
 "apri_ableton": {"it": "Apri Ableton Live.", "en": "Open Ableton Live.", "de": "Öffne Ableton Live.", "es": "Abre Ableton Live.", "fr": "Ouvre Ableton Live."},
 "porta_avanti": {"it": "Porta Ableton in primo piano per vedere l'illuminazione.", "en": "Bring Ableton to the front to see the highlight.", "de": "Hol Ableton in den Vordergrund, um die Markierung zu sehen.", "es": "Trae Ableton al frente para ver el resaltado.", "fr": "Mets Ableton au premier plan pour voir la surbrillance."},
 "ricerca_attiva": {"it": "Nel Browser è rimasta una ricerca vecchia: cancellala e il tasto comparirà.", "en": "An old search is still active in the Browser: clear it and the button will appear.", "de": "Im Browser ist noch eine alte Suche aktiv: lösche sie, dann erscheint die Taste.", "es": "Queda una búsqueda antigua en el Navegador: bórrala y aparecerá el botón.", "fr": "Une ancienne recherche est restée dans le Navigateur : efface-la et le bouton apparaîtra."},
 "ricerca_bolla": {"it": "La ricerca è ancora attiva: clicca qui per cancellarla", "en": "The search is still active: click here to clear it", "de": "Die Suche ist noch aktiv: hier klicken, um sie zu löschen", "es": "La búsqueda sigue activa: haz clic aquí para borrarla", "fr": "La recherche est encore active : clique ici pour l'effacer"},
 "non_vedo": {"it": "Non vedo ancora il tasto sullo schermo: segui il testo qui sopra, oppure premi ⟳ Ripeti.", "en": "I can't see the button on screen yet: follow the text above, or press ⟳ Repeat.", "de": "Ich sehe die Taste noch nicht: folge dem Text oben oder drücke ⟳ Wiederholen.", "es": "Todavía no veo el botón en pantalla: sigue el texto de arriba o pulsa ⟳ Repetir.", "fr": "Je ne vois pas encore le bouton à l'écran : suis le texte ci-dessus ou appuie sur ⟳ Répéter."},
 "tu": {"it": "Tu", "en": "You", "de": "Du", "es": "Tú", "fr": "Toi"},
 "lezione_pronta": {"it": "📘 Lezione pronta: {t}", "en": "📘 Ready-made lesson: {t}", "de": "📘 Fertige Lektion: {t}", "es": "📘 Lección lista: {t}", "fr": "📘 Leçon prête : {t}"},
 "sta_guardando": {"it": "MPJ ({nome}) sta guardando lo schermo e pensando…", "en": "MPJ ({nome}) is looking at the screen and thinking…", "de": "MPJ ({nome}) schaut auf den Bildschirm und denkt nach…", "es": "MPJ ({nome}) está mirando la pantalla y pensando…", "fr": "MPJ ({nome}) regarde l'écran et réfléchit…"},
 "sto_pensando": {"it": "sto pensando…", "en": "thinking…", "de": "denke nach…", "es": "pensando…", "fr": "je réfléchis…"},
 "ai_errore": {"it": "L'AI non ha risposto: {err}", "en": "The AI didn't answer: {err}", "de": "Die KI hat nicht geantwortet: {err}", "es": "La IA no ha respondido: {err}", "fr": "L'IA n'a pas répondu : {err}"},
 "ollama_giu": {"it": "L'AI locale (Ollama) non risponde. Aprila dal menu Start (cerca «Ollama») e richiedi. Le lezioni funzionano comunque.", "en": "The local AI (Ollama) isn't responding. Open it from the Start menu (search «Ollama») and ask again. Lessons still work.", "de": "Die lokale KI (Ollama) antwortet nicht. Öffne sie über das Startmenü (suche «Ollama») und frag nochmal. Die Lektionen funktionieren trotzdem.", "es": "La IA local (Ollama) no responde. Ábrela desde el menú Inicio (busca «Ollama») y vuelve a preguntar. Las lecciones funcionan igual.", "fr": "L'IA locale (Ollama) ne répond pas. Ouvre-la depuis le menu Démarrer (cherche « Ollama ») et redemande. Les leçons marchent quand même."},
 "ti_illumino": {"it": "Ti illumino i tasti:", "en": "I'll light up the buttons:", "de": "Ich leuchte dir die Tasten auf:", "es": "Te ilumino los botones:", "fr": "J'éclaire les boutons :"},
 "tab_hint": {"it": "Premi il tasto Tab per passare alla Vista Sessione", "en": "Press Tab to switch to Session View", "de": "Drücke Tab, um zur Session-Ansicht zu wechseln", "es": "Pulsa Tab para pasar a la Vista Session", "fr": "Appuie sur Tab pour passer à la vue Session"},
 "tab_warn": {"it": "Questo passo si fa nella Vista Sessione: clicca su Ableton e premi Tab.", "en": "This step is done in Session View: click on Ableton and press Tab.", "de": "Dieser Schritt erfolgt in der Session-Ansicht: klicke in Ableton und drücke Tab.", "es": "Este paso se hace en la Vista Session: haz clic en Ableton y pulsa Tab.", "fr": "Cette étape se fait dans la vue Session : clique dans Ableton et appuie sur Tab."},
 "tab_hint_arr": {"it": "Premi il tasto Tab per passare all'Arrangiamento", "en": "Press Tab to switch to Arrangement View", "de": "Drücke Tab, um zur Arrangement-Ansicht zu wechseln", "es": "Pulsa Tab para pasar a la Vista Arrangement", "fr": "Appuie sur Tab pour passer à la vue Arrangement"},
 "tab_warn_arr": {"it": "Questo passo si fa nella Vista Arrangiamento: clicca su Ableton e premi Tab.", "en": "This step is done in Arrangement View: click on Ableton and press Tab.", "de": "Dieser Schritt erfolgt in der Arrangement-Ansicht: klicke in Ableton und drücke Tab.", "es": "Este paso se hace en la Vista Arrangement: haz clic en Ableton y pulsa Tab.", "fr": "Cette étape se fait dans la vue Arrangement : clique dans Ableton et appuie sur Tab."},
 "st_hint_dev": {"it": "Premi Shift+Tab per vedere strumenti ed effetti", "en": "Press Shift+Tab to see instruments and effects", "de": "Drücke Shift+Tab für Instrumente und Effekte", "es": "Pulsa Shift+Tab para ver instrumentos y efectos", "fr": "Appuie sur Maj+Tab pour voir instruments et effets"},
 "st_warn_dev": {"it": "Qui in basso c'è l'editor della clip: premi Shift+Tab per passare ai dispositivi.", "en": "The clip editor is open at the bottom: press Shift+Tab to switch to devices.", "de": "Unten ist der Clip-Editor offen: drücke Shift+Tab für die Geräte.", "es": "Abajo está el editor de clips: pulsa Shift+Tab para ver los dispositivos.", "fr": "En bas c'est l'éditeur de clip : appuie sur Maj+Tab pour voir les devices."},
 "warn_seleziona_traccia": {"it": "Clicca sul nome di una traccia: in basso compariranno i suoi dispositivi.", "en": "Click on a track name: its devices will appear at the bottom.", "de": "Klicke auf einen Spurnamen: unten erscheinen ihre Geräte.", "es": "Haz clic en el nombre de una pista: abajo aparecerán sus dispositivos.", "fr": "Clique sur le nom d'une piste : ses devices apparaîtront en bas."},
 "st_hint_clip": {"it": "Premi Shift+Tab per vedere le note della clip", "en": "Press Shift+Tab to see the clip's notes", "de": "Drücke Shift+Tab für die Noten des Clips", "es": "Pulsa Shift+Tab para ver las notas del clip", "fr": "Appuie sur Maj+Tab pour voir les notes du clip"},
 "st_warn_clip": {"it": "Qui in basso ci sono i dispositivi: premi Shift+Tab (o doppio clic sulla clip) per aprire l'editor della clip.", "en": "The devices are shown at the bottom: press Shift+Tab (or double-click the clip) to open the clip editor.", "de": "Unten sind die Geräte: drücke Shift+Tab (oder Doppelklick auf den Clip), um den Clip-Editor zu öffnen.", "es": "Abajo están los dispositivos: pulsa Shift+Tab (o doble clic en el clip) para abrir el editor de clips.", "fr": "En bas ce sont les devices : appuie sur Maj+Tab (ou double-clic sur le clip) pour ouvrir l'éditeur de clip."},
 "warn_doppio_clip": {"it": "Fai doppio clic su una clip per aprire il suo editor.", "en": "Double-click a clip to open its editor.", "de": "Doppelklicke auf einen Clip, um seinen Editor zu öffnen.", "es": "Haz doble clic en un clip para abrir su editor.", "fr": "Double-clique sur un clip pour ouvrir son éditeur."},
 "mic_nessuno": {"it": "Non trovo nessun microfono collegato.", "en": "No microphone found.", "de": "Kein Mikrofon gefunden.", "es": "No encuentro ningún micrófono.", "fr": "Aucun micro trouvé."},
 "mic_bloccato": {"it": "Il microfono non si apre: controlla in Windows > Privacy > Microfono che le app desktop possano usarlo.", "en": "The microphone won't open: check in Windows > Privacy > Microphone that desktop apps may use it.", "de": "Das Mikrofon öffnet sich nicht: prüfe unter Windows > Datenschutz > Mikrofon, ob Desktop-Apps es nutzen dürfen.", "es": "El micrófono no se abre: comprueba en Windows > Privacidad > Micrófono que las apps de escritorio puedan usarlo.", "fr": "Le micro ne s'ouvre pas : vérifie dans Windows > Confidentialité > Microphone que les applis de bureau peuvent l'utiliser."},
 "mic_silenzio": {"it": "Non ho sentito niente. Premi 🎤 e parla vicino al microfono.", "en": "I didn't hear anything. Press 🎤 and speak close to the mic.", "de": "Ich habe nichts gehört. Drücke 🎤 und sprich nah am Mikrofon.", "es": "No he oído nada. Pulsa 🎤 y habla cerca del micrófono.", "fr": "Je n'ai rien entendu. Appuie sur 🎤 et parle près du micro."},
 "traduci_lezioni": {"it": "Traduci le lezioni con l'AI", "en": "Translate lessons with AI", "de": "Lektionen mit KI übersetzen", "es": "Traducir las lecciones con IA", "fr": "Traduire les leçons avec l'IA"},
 "traduzione_in_corso": {"it": "Traduco le lezioni…", "en": "Translating lessons…", "de": "Übersetze Lektionen…", "es": "Traduciendo lecciones…", "fr": "Traduction des leçons…"},
 "traduzione_fatta": {"it": "✓ Lezioni tradotte.", "en": "✓ Lessons translated.", "de": "✓ Lektionen übersetzt.", "es": "✓ Lecciones traducidas.", "fr": "✓ Leçons traduites."},
 "richiede_magenta": {"it": "⚠ Richiede Magenta Studio (plugin gratuito) e Max for Live.", "en": "⚠ Requires Magenta Studio (free plug-in) and Max for Live.", "de": "⚠ Benötigt Magenta Studio (kostenloses Plug-in) und Max for Live.", "es": "⚠ Requiere Magenta Studio (plugin gratuito) y Max for Live.", "fr": "⚠ Nécessite Magenta Studio (plug-in gratuit) et Max for Live."},
 "manca_magenta": {"it": "Magenta Studio non è installato.", "en": "Magenta Studio is not installed.", "de": "Magenta Studio ist nicht installiert.", "es": "Magenta Studio no está instalado.", "fr": "Magenta Studio n'est pas installé."},
 "installa_magenta": {"it": "È un plugin AI gratuito di Google. Per installarlo:\n1. Premi «Scarica gratis» e scarica il file .amxd dal sito di Magenta.\n2. Copia il file in questa cartella (te la apro io):\n{cartella}\n3. In Ableton il plugin comparirà nel Browser: cerca «magenta». Poi riapri questa lezione.", "en": "It's a free AI plug-in by Google. To install it:\n1. Click «Download free» and download the .amxd file from the Magenta website.\n2. Copy the file into this folder (I'll open it for you):\n{cartella}\n3. In Ableton the plug-in will appear in the Browser: search «magenta». Then open this lesson again.", "de": "Es ist ein kostenloses KI-Plug-in von Google. So installierst du es:\n1. Klicke auf «Kostenlos herunterladen» und lade die .amxd-Datei von der Magenta-Website.\n2. Kopiere die Datei in diesen Ordner (ich öffne ihn für dich):\n{cartella}\n3. In Ableton erscheint das Plug-in im Browser: suche «magenta». Öffne dann diese Lektion erneut.", "es": "Es un plugin de IA gratuito de Google. Para instalarlo:\n1. Pulsa «Descargar gratis» y descarga el archivo .amxd del sitio de Magenta.\n2. Copia el archivo en esta carpeta (te la abro yo):\n{cartella}\n3. En Ableton el plugin aparecerá en el Navegador: busca «magenta». Luego vuelve a abrir esta lección.", "fr": "C'est un plug-in IA gratuit de Google. Pour l'installer :\n1. Clique sur «Télécharger gratuitement» et télécharge le fichier .amxd sur le site de Magenta.\n2. Copie le fichier dans ce dossier (je l'ouvre pour toi) :\n{cartella}\n3. Dans Ableton, le plug-in apparaîtra dans le Navigateur : cherche «magenta». Puis rouvre cette leçon."},
 "serve_m4l": {"it": "Nota: Magenta funziona solo con Max for Live, incluso in Ableton Live Suite (in Live Standard va aggiunto a parte; in Intro e Lite non c'è).", "en": "Note: Magenta only works with Max for Live, included in Ableton Live Suite (in Live Standard it's a separate add-on; Intro and Lite don't have it).", "de": "Hinweis: Magenta funktioniert nur mit Max for Live, das in Ableton Live Suite enthalten ist (in Live Standard als separates Add-on; Intro und Lite haben es nicht).", "es": "Nota: Magenta solo funciona con Max for Live, incluido en Ableton Live Suite (en Live Standard es un complemento aparte; Intro y Lite no lo tienen).", "fr": "Remarque : Magenta fonctionne uniquement avec Max for Live, inclus dans Ableton Live Suite (dans Live Standard c'est un module séparé ; Intro et Lite ne l'ont pas)."},
 "scarica_gratis": {"it": "Scarica gratis", "en": "Download free", "de": "Kostenlos herunterladen", "es": "Descargar gratis", "fr": "Télécharger gratuitement"},
 "gia_installato": {"it": "L'ho già installato, continua", "en": "I already installed it, continue", "de": "Schon installiert, weiter", "es": "Ya lo instalé, continuar", "fr": "Déjà installé, continuer"},
 "lic_beta": {"it": "Versione Beta: tutto gratis e sbloccato. Grazie per provarla!", "en": "Beta version: everything free and unlocked. Thanks for testing!", "de": "Beta-Version: alles kostenlos und freigeschaltet. Danke fürs Testen!", "es": "Versión beta: todo gratis y desbloqueado. ¡Gracias por probarla!", "fr": "Version bêta : tout est gratuit et débloqué. Merci de la tester !"},
 "lic_dev": {"it": "Versione di sviluppo: tutto sbloccato.", "en": "Development version: everything unlocked.", "de": "Entwicklerversion: alles freigeschaltet.", "es": "Versión de desarrollo: todo desbloqueado.", "fr": "Version de développement : tout est débloqué."},
 "lic_scaduta": {"it": "Licenza non valida o scaduta: versione Gratuita.", "en": "License invalid or expired: Free version.", "de": "Lizenz ungültig oder abgelaufen: kostenlose Version.", "es": "Licencia no válida o caducada: versión Gratuita.", "fr": "Licence invalide ou expirée : version Gratuite."},
 "lic_free": {"it": "Versione Gratuita.", "en": "Free version.", "de": "Kostenlose Version.", "es": "Versión Gratuita.", "fr": "Version Gratuite."},
 "lic_pro": {"it": "MPJ Pro attivo", "en": "MPJ Pro active", "de": "MPJ Pro aktiv", "es": "MPJ Pro activo", "fr": "MPJ Pro actif"},
 "lic_fino": {"it": "fino al {d}", "en": "until {d}", "de": "bis {d}", "es": "hasta el {d}", "fr": "jusqu'au {d}"},
 "lic_vita": {"it": "a vita", "en": "lifetime", "de": "lebenslang", "es": "de por vida", "fr": "à vie"},
 "lic_abbonamento": {"it": "abbonamento", "en": "subscription", "de": "Abo", "es": "suscripción", "fr": "abonnement"},
 "lic_rinnovo": {"it": "rinnovo {d}", "en": "renews {d}", "de": "Verlängerung {d}", "es": "renovación {d}", "fr": "renouvellement {d}"},
 "lic_non_valido": {"it": "Codice non valido.", "en": "Invalid code.", "de": "Ungültiger Code.", "es": "Código no válido.", "fr": "Code invalide."},
 "lic_codice_scaduto": {"it": "Questo codice è scaduto.", "en": "This code has expired.", "de": "Dieser Code ist abgelaufen.", "es": "Este código ha caducado.", "fr": "Ce code a expiré."},
 "lic_offline": {"it": "Non riesco a verificare il codice (internet?): {err}", "en": "Can't verify the code (internet?): {err}", "de": "Code kann nicht geprüft werden (Internet?): {err}", "es": "No puedo verificar el código (¿internet?): {err}", "fr": "Impossible de vérifier le code (internet ?) : {err}"},
 "lic_altro": {"it": "Questo codice non è di MPJ Pro.", "en": "This code is not for MPJ Pro.", "de": "Dieser Code ist nicht für MPJ Pro.", "es": "Este código no es de MPJ Pro.", "fr": "Ce code n'est pas pour MPJ Pro."},
}
