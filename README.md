# MPJ — Music Production Jarvis  *(beta)*

**MPJ teaches you Ableton Live by lighting up the exact button to click, step by step.**


https://github.com/user-attachments/assets/2f2cbbf8-05eb-4c86-bc65-b0408f90dfaf

Ask a question in your own words (typed or spoken) and MPJ answers and guides you on screen.

> 🇮🇹 MPJ ti insegna Ableton Live illuminando il tasto giusto da cliccare, passo dopo passo.
> Fai una domanda con parole tue (scritta o a voce): MPJ risponde e ti guida sullo schermo.

## Features
- Guided lessons with on-screen highlights that advance automatically when you click
- AI assistant: Gemini or Claude (your own API key) or local Ollama — it sees Ableton's screen and points to controls
- Voice questions 🎤
- Interface in English, Italiano, Deutsch, Español, Français
- Works with Ableton Live 12 on Windows

## Set up the AI (2 minutes)
Lessons work right away. To ask questions in your own words, by text or voice, MPJ needs an AI "brain":

**Gemini (recommended, free)**
1. Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey), sign in with Google, click **Create API key** and copy it.
2. In MPJ open **Settings → MPJ's brain → Gemini**, paste the key and click **Save key and test**.

**Claude (paid, very accurate)**: create a key at [console.anthropic.com](https://console.anthropic.com), then **Settings → MPJ's brain → Claude**.

**Offline (Ollama)**: install [Ollama](https://ollama.com), run `ollama pull qwen2.5:14b`, then choose **Local AI Ollama**. Slower, needs a powerful PC.

Keys are stored **encrypted on your PC** (Windows DPAPI) and are sent only to Google or Anthropic, never to the MPJ developer. Voice questions require the Gemini key.

> 🇮🇹 Le lezioni funzionano subito. Per fare domande serve una chiave AI: la più semplice è **Gemini, gratis** su aistudio.google.com/apikey → in MPJ **Impostazioni → Cervello di MPJ → Gemini** → incolla → **Salva la chiave e prova**.

## Status
**Free public beta** — everything is unlocked. Feedback and bug reports are very welcome in Issues.

## Install (from source)
```
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\pythonw mpj.py
```
Or download the ready-made Windows build from **Releases**.

## Privacy
Anonymous error reports are **opt-in**. Screenshots, questions, project or file names are never sent. See [PRIVACY.md](PRIVACY.md).

## License
[PolyForm Noncommercial 1.0.0](LICENSE.md): free to use, study and improve for non-commercial purposes.
Commercial use or resale is not allowed without permission. Contributions require the [CLA](CONTRIBUTING.md).

*MPJ is an independent project and is not affiliated with or endorsed by Ableton AG.*
