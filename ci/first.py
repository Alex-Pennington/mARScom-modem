import glob, os
for f in sorted(glob.glob("r/x86/*.trace")):
    a = open(f, errors="replace").read().splitlines(); b = open(f.replace("/x86/", "/arm/"), errors="replace").read().splitlines()
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
    print("TRC", os.path.basename(f), "lines", len(a), len(b), "first different", n, "of which differ", sum(x != y for x, y in zip(a, b)))
    if n is not None:
        for i in range(max(0, n - 3), n + 6): print("TRC  x86", i, a[i][:230] if i < len(a) else ""); print("TRC  arm", i, b[i][:230] if i < len(b) else "")
for a in ("x86", "arm"): print("TRC flags", a, open(f"r/{a}/flags.txt").read()[:600].replace("\n", " | "))
