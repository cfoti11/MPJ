import sys, os, time, json, traceback, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jarvis import ai
out = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_ai2_log.txt"), "w", encoding="utf-8")
sysmsg = ai.SYSTEM.format(kb=ai.knowledge(), esempio=ai.ESEMPIO)
out.write(f"system chars {len(sysmsg)}\n"); out.flush()
q = "come faccio a far suonare più forte la cassa rispetto al resto?"
for model, ctx in [("qwen2.5:14b", 4096), ("qwen2.5:7b", 4096), ("qwen2.5:14b", 8192)]:
    t = time.time()
    try:
        r = requests.post(ai.OLLAMA + "/api/chat", json={"model": model, "messages": [
            {"role": "system", "content": sysmsg}, {"role": "user", "content": "ELEMENTI VISIBILI ORA:\n[]\n\nDOMANDA: " + q}],
            "stream": False, "format": ai.SCHEMA, "options": {"temperature": 0.2, "num_ctx": ctx}}, timeout=600)
        j = r.json()
        out.write(f"{model} ctx{ctx} {r.status_code} {time.time()-t:.0f}s prompt_tokens={j.get('prompt_eval_count')} \n{j.get('message',{}).get('content','')[:700]}\n\n")
    except Exception:
        out.write(f"{model} ctx{ctx} EXC {time.time()-t:.0f}s {traceback.format_exc()[-400:]}\n")
    out.flush()
