#!/usr/bin/env python3
"""score.py DIR...: per run, blocks lost today and what each retry scale would do (full blocks only)."""
import sys, numpy as np, json
from pathlib import Path
out = []
for d in sys.argv[1:]:
    d = Path(d)
    sent = np.unpackbits(np.frombuffer((d / "sent.bin").read_bytes(), np.uint8), bitorder="little")
    raw = (d / "x.bin").read_bytes(); i = 0; today = {}; tries = {}
    while i < len(raw):
        j = raw.index(b"\n", i); h = raw[i:j].split(); i = j + 1
        tag, bi, sc, param, r, secs, n = h[0].decode(), int(h[1]), float(h[2]), int(h[3]), float(h[4]), float(h[5]), int(h[6])
        w = np.frombuffer(raw[i:i + n], np.uint8); i += n
        if (bi + 1) * n > len(sent):
            continue
        e = int((w != sent[bi * n:(bi + 1) * n]).sum())
        rec = dict(e=e, raw=r, s=secs, hard=float(h[7]), s2=float(h[8]), lost=int(h[9]), er=int(h[10]), settled=int(h[11]) if len(h) > 11 else -1, traw=float(h[12]) if len(h) > 12 else -1)
        if tag == "today": today[bi] = rec
        else: tries[(bi, sc, param)] = rec
    retried = sorted({k[0] for k in tries})
    lost = [b for b in today if today[b]["e"]]
    res = dict(run=d.name, blocks=len(today), lost=len(lost), retried=len(retried))
    for sc in (0.1, 0.2, 0.3):
        for mode in ("param", "29tap", "both"):
            resc = false = worse = 0; secs = []
            for b in retried:
                seq = [1] if mode == "param" else [0] if mode == "29tap" else [1, 0]
                t = 0; acc = None
                for p in seq:
                    x = tries[(b, sc, p)]; t += x["s"]
                    if x["raw"] <= 0.01: acc = x; break
                secs.append(t)
                if acc:
                    if acc["e"]: false += 1
                    if today[b]["e"] and not acc["e"]: resc += 1
                    if acc["e"] > today[b]["e"]: worse += 1
            res[f"{sc}/{mode}"] = (resc, false, worse, round(float(np.mean(secs)), 2) if secs else 0, round(max(secs), 2) if secs else 0)
    res["today_s_retried"] = round(float(np.mean([today[b]["s"] for b in retried])), 2) if retried else 0
    res["lost_blocks"] = [(b, today[b]["e"], round(today[b]["raw"], 4), round(today[b]["s2"], 3), today[b]["lost"]) for b in lost][:30]
    res["settled_retried"] = [sum(today[b]["settled"] == 1 for b in retried), sum(today[b]["settled"] == 1 and today[b]["e"] > 0 for b in retried)]
    res["rescued_blocks"] = [(b, sc, p, tries[(b, sc, p)]["raw"]) for b in lost for sc in (0.1, 0.2, 0.3) for p in (1, 0) if (b, sc, p) in tries and not tries[(b, sc, p)]["e"]][:40]
    res["retried_right_today"] = sum(today[b]["e"] == 0 for b in retried)
    out.append(res)
for r in out:
    print(json.dumps(r))
