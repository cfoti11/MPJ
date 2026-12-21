import requests, json, time, os
out = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_ai_log.txt"), "w", encoding="utf-8")
for opts in [{"num_ctx": 8192}, {"num_ctx": 4096}, {}]:
    for fmt in ["json", None]:
        t = time.time()
        body = {"model": "qwen2.5:7b", "messages": [{"role": "user", "content": "Rispondi in JSON {\"risposta\": \"...\"}: cos'è un riverbero?"}], "stream": False, "options": opts}
        if fmt: body["format"] = fmt
        try:
            r = requests.post("http://127.0.0.1:11434/api/chat", json=body, timeout=240)
            out.write(f"{opts} {fmt} -> {r.status_code} {time.time()-t:.1f}s {r.text[:400]}\n")
        except Exception as e:
            out.write(f"{opts} {fmt} -> EXC {e}\n")
        out.flush()
r = requests.get("http://127.0.0.1:11434/api/ps"); out.write("PS " + r.text[:500] + "\n")
r = requests.get("http://127.0.0.1:11434/api/version"); out.write("VER " + r.text + "\n")
