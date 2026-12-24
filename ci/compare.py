import glob, json, os
L = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob("r/*/*.json"))}
print("CMP", {k: (len(v), sum("err" in x for x in v.values())) for k, v in L.items()})
for a in L: print("CMP x86", a, {s: sum(L["x86"][k].get(s) != L[a][k].get(s) for k in L["x86"]) for s in ("tx", "channel", "received", "errors")})
for f in sorted(glob.glob("r/*/tab.txt")): print("CMP", f, open(f).read().split())
for k in sorted(L["x86"]):
    e={a: L[a][k].get("errors") for a in L}
    if len(set(e.values()))>1: print("CMP", k, e)
