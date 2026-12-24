import json, sys, glob
def load(a):
    d = {}
    for f in glob.glob(f"r/repeat-{a}-*/rows.json"): d.update(json.load(open(f)))
    return d
x, a = load("X64"), load("ARM64")
assert x and set(x) == set(a), (len(x), len(a), set(x) ^ set(a))
diff = [k for k in sorted(x) if (x[k]["record"], x[k]["files"], x[k]["exit"]) != (a[k]["record"], a[k]["files"], a[k]["exit"])]
ran = [k for k in x if x[k]["exit"] in (0, 1)]
print("steps", len(x), "ran", len(ran), "with bit errors", sum(bool(x[k]["record"].get("bit_errors")) for k in ran), "different", len(diff))
print("not run:", {k: (v["exit"], v["err"][-90:]) for k, v in x.items() if v["exit"] not in (0, 1)})
print("stage files compared per step:", sorted({len(x[k]["files"]) for k in ran}))
for k in diff: print("DIFF", k, x[k], a[k])
s, t = (json.load(open(f"r/stages-{q}/stages.json")) for q in ("X64", "ARM64"))
print("serial_stages equal:", s == t, {k: v["score"]["bit_errors"] for k, v in s.items()})
sys.exit(bool(diff) or s != t or not ran)
