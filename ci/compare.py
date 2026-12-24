import json
L = {k: json.load(open(f"r/{k}/{k}.json")) for k in ("x86", "x86nofma", "arm")}
print({k: (len(v), sum("err" in x for x in v.values())) for k, v in L.items()}, next((x for v in L.values() for x in v.values() if "err" in x), ""))
for a, b in (("x86", "arm"), ("x86", "x86nofma"), ("x86nofma", "arm")):
    for s in ("tx", "channel", "received"):
        d = [k for k in L[a] if L[a][k].get(s) != L[b][k].get(s)]
        print("CMP", a, b, s, "different", len(d), "of", len(L[a]), d[:4])
for k in sorted(L["x86"]):
    e = [L[a][k].get("errors") for a in L]
    if len(set(e)) > 1: print("ERR", k, dict(zip(L, e)))
