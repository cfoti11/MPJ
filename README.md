# MPJ — Music Production Jarvis  *(beta)*

**MPJ teaches you Ableton Live by lighting up the exact button to click, step by step.**
Ask a question in your own words (typed or spoken) and MPJ answers and guides you on screen.

> 🇮🇹 MPJ ti insegna Ableton Live illuminando il tasto giusto da cliccare, passo dopo passo.
> Fai una domanda con parole tue (scritta o a voce): MPJ risponde e ti guida sullo schermo.

## Features
- Guided lessons with on-screen highlights that advance automatically when you click
- AI assistant: Gemini or Claude (your own API key) or local Ollama — it sees Ableton's screen and points to controls
- Voice questions 🎤
- Interface in English, Italiano, Deutsch, Español, Français
- Works with Ableton Live 12 on Windows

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
