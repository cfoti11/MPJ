"""Scarica gli errori non risolti di MPJ da Sentry e stampa un rapporto in Markdown (per GitHub Actions)."""
import json, os, sys, urllib.request, datetime

HOST, ORG, PROJ = "https://de.sentry.io", "mpj-tl", "mpj"
TOKEN = os.environ.get("SENTRY_TOKEN", "")


def get(path):
    req = urllib.request.Request(HOST + path, headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    ora = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    if not TOKEN:
        print(f"Rapporto del {ora}\n\n⚠️ Manca il secret SENTRY_TOKEN: impossibile leggere Sentry.")
        return
    try:
        issues = get(f"/api/0/projects/{ORG}/{PROJ}/issues/?query=is:unresolved&statsPeriod=24h&limit=50")
    except Exception as e:
        print(f"Rapporto del {ora}\n\n⚠️ Errore nel leggere Sentry: {e}")
        return
    righe = [f"Rapporto del {ora} — errori non risolti: **{len(issues)}**", ""]
    if not issues:
        righe.append("Nessun errore aperto. ✅")
    for it in issues:
        stats = it.get("stats", {}).get("24h", [])
        ultime24 = sum(p[1] for p in stats) if stats else "?"
        righe += [f"### {it.get('shortId')} · {it.get('title')}",
                  f"- livello: {it.get('level')} · eventi totali: {it.get('count')} · ultime 24h: {ultime24} · utenti: {it.get('userCount')}",
                  f"- dettaglio: {it.get('culprit') or '-'}",
                  f"- primo: {it.get('firstSeen')} · ultimo: {it.get('lastSeen')}"]
        if it.get("level") == "error":
            try:
                ev = get(f"/api/0/issues/{it['id']}/events/latest/")
                extra = (ev.get("context") or {})
                traccia = str(extra.get("traccia") or "")[-2500:]
                ver = (ev.get("release") or {}).get("version") if isinstance(ev.get("release"), dict) else ev.get("release")
                righe.append(f"- versione: {ver}")
                if traccia:
                    righe += ["", "```", traccia, "```"]
            except Exception as e:
                righe.append(f"- (traccia non disponibile: {e})")
        righe.append("")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
