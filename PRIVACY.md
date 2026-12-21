# MPJ – Informativa sulla privacy (bozza)

MPJ funziona sul tuo computer. Queste sono le uniche informazioni che possono uscire dal tuo PC:

## 1. Segnalazioni anonime degli errori (solo se le attivi)
Al primo avvio MPJ chiede se vuoi inviarle; puoi cambiare idea in Impostazioni.
Contengono: tipo di errore e dettagli tecnici, lezione e passo in cui è successo, versione di MPJ, di Windows
e di Ableton Live, e un numero casuale generato all'installazione (non contiene nome, email o altri dati).
Non contengono MAI: screenshot, domande scritte o dette, nomi di progetti, file o percorsi con il tuo nome utente.
Una copia di ogni segnalazione resta sempre sul tuo PC in %APPDATA%\MPJ\segnalazioni.jsonl.

## 2. Domande all'AI online (solo se scegli Gemini o Claude e inserisci la tua chiave)
Quando fai una domanda, MPJ invia al servizio scelto (Google o Anthropic) la domanda, uno screenshot dello schermo
e l'elenco dei pulsanti visibili di Ableton, per poterti rispondere e illuminare i tasti giusti.
Si applicano le condizioni del servizio scelto. Con l'AI locale (Ollama) non esce niente.

## 3. Voce (tasto 🎤)
L'audio registrato viene inviato a Google Gemini solo per trasformarlo in testo.

## Dove sono i tuoi dati
Impostazioni e chiavi API: %APPDATA%\MPJ (le chiavi sono cifrate con Windows e leggibili solo dal tuo utente).

Titolare / contatto: Cristiano Foti, cfoti11@gmail.com
