import json, glob, os
L = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob("r/*/*.json"))}
print("CMP", {k: (len(v), sum("err" in x for x in v.values())) for k, v in L.items()}, next((x for v in L.values() for x in v.values() if "err" in x), ""))
for a in L:
    if a != "x86":
        print("CMP x86", a, {s: sum(L["x86"][k].get(s) != L[a][k].get(s) for k in L["x86"]) for s in ("tx", "channel", "received")})
for k in sorted(L["x86"]): print("ERR", k, {a: L[a][k].get("errors") for a in L})
P = {f.split("/")[1]: dict(l.split()[1:3] for l in open(f)) for f in sorted(glob.glob("r/*/probe.txt"))}
for n in P["x86"]: print("PRB", n, {a: P[a].get(n) == P["x86"][n] for a in P})
for a in P: print("SAME", a, "cabs_same==abs:", P[a]["same"] == P[a]["hypot"], P[a]["same_small"] == P[a]["hypot_small"])
for f in sorted(glob.glob("r/*/nm.txt")): print("NM", f, " ".join(open(f).read().split()))
