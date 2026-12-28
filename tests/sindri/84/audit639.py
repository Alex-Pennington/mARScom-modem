#!/usr/bin/env python3
"""I18. Check public plans, then optionally join already-verified private ARM receipts.

No network, receiver or job submission. The optional input must be one verified
accepted result per planned task, with the matching original receipt and an
independently trusted task-to-digest manifest. No retry selection by timestamp.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
from types import SimpleNamespace

MODEM = "4293d72c332445a03887b10cc13cab26ef305287"
PATCH = "c435bf17874d41c5c6febb27f78fb6f7ac7d8a6b92a18c9a29f96e5e4b1e8f87"
# Library SHA256, job.yaml SHA256, task count, inputs, non-smoke cells, final request.
PINS = {
    "74": ("a6ab1c4f43bc6f7db03393df831ebdc2dcafe72e1956f1ecd9bb39f2c0965e70",
           "827acf2287470d0241abec7a8cc1616f914292fb23503cc8be58e19def4ee99a",
           1549, 516, 13416, "1798193387178966882-be4b00d0bd18"),
    "79": ("fdf466763fc254cec8ae03836022248e6e1a923f0fc53d6558a0027b9bf0dd92",
           "d7059350aa8513b6162a2fdc5a1ebcfef18ca6a10365ea68f1a0c8ada0077f9a",
           2641, 2400, 21600, "1798209390877770963-6f8933cf9c48"),
}


def sha(x):
    return hashlib.sha256(x).hexdigest()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(items):
    d = dict(items)
    need(len(d)==len(items), "duplicate JSON key")
    return d


def load(root, phase):
    lib_hash, job_hash, count, n, total, request = PINS[phase]
    src = (root/phase/"screen_lib.py").read_bytes()
    job = (root/phase/"job.yaml").read_bytes()
    need(sha(src)==lib_hash and sha(job)==job_hash, "public plan or job drift")
    env = {"__name__":"pinned_plan"}
    exec(compile(src, "pinned_plan", "exec"), env)
    lib = SimpleNamespace(**env)
    tasks = lib.plan()
    rows = {r["input"]: r for r in lib.inputs()}
    manifest = re.findall(r"^- id: (\S+)\n  group: screen\n  seed: (\d+)$", job.decode(), re.M)
    need(len(manifest)==len(tasks)==count and len(rows)==n, "missing task or input")
    need([(k,int(v)) for k,v in manifest]==[(k,r["channel_seed"]) for k,r in tasks.items()],
         "manifest task order or seed mismatch")
    binaries = dict(re.findall(r"^    build/(?:bM/bin|conformance)/(\w+): ([a-f0-9]{64})$",job.decode(),re.M))
    need(len(binaries)==4,"binary pins")
    cells = [(r["input"],p,c) for k,r in tasks.items() if k!=lib.SMOKE for p,c in r["observations"]]
    want = {(name,p,c) for name in rows for p,c in lib.observations()}
    need(set(cells)==want and len(cells)==len(want)==total, "split coverage")
    return SimpleNamespace(lib=lib,tasks=tasks,rows=rows,binaries=binaries,request=request,
                           plan_hash=sha(lib.encode(tasks)),size=total)


def sign(gain,loss):
    n = gain+loss
    return sum(math.comb(n,j) for j in range(gain,n+1))/2**n


def bounds(n,base,trial):
    """Sharp bounds from two wrong counts alone on one common stratum."""
    need(0<=base<=n and 0<=trial<=n,"bad marginals")
    return dict(shared=[max(0,trial+base-n),min(trial,base)],
                new=[max(0,trial-base),min(trial,n-base)])


def public(a,b):
    need(a.binaries==b.binaries,"binary drift")
    for key in ("channel_seed","payload_seed"):
        x,y = [{r[key] for r in s.rows.values()} for s in (a,b)]
        need(len(x)==len(a.rows) and len(y)==len(b.rows) and x.isdisjoint(y),"seed reuse")
    for spec in (a,b):
        print(spec.lib.DESIGN,spec.plan_hash,len(spec.tasks),spec.size,
              dict(Counter(t["kind"] for t in spec.rows.values())))
    low = [r for r in b.rows.values() if r["mode"]=="2400S" and r["kind"]=="white" and r["snr_db"]==8]
    need(Counter(x["bytes"] for x in low)=={2048:160,9600:20},"low-SNR coverage")
    # Controller summaries from #79 comment 8074289938. No case-level inference.
    quiet = sum(r["kind"]!="fading" for r in b.rows.values())
    fading = len(b.rows)-quiet
    for p,base,cand,g,l,bq,cq,cf,df in (
            ("MF",2212,2340,132,4,12,10,1,5),("ML",2287,2315,28,0,13,12,0,6)):
        need(cand-base==g-l,"aggregate net discrepancy")
        print(p,"sign",sign(g,l),"quiet vs short",bounds(quiet,bq,cq),
              "fading vs short",bounds(fading,0,cf),"d50 vs candidate",bounds(fading,cf,df))
    print("MF sixth pass sign",sign(80,1))


def check_row(spec, r):
    task = spec.tasks.get(r["task_id"])
    need(task is not None, "unplanned task")
    msg = spec.lib.payload(task["payload_seed"],task["bytes"])
    fields = dict(schema=spec.lib.SCHEMA,design=spec.lib.DESIGN,input=task["input"],
                  seed=task["channel_seed"],payload_sha256=sha(msg),plan_sha256=spec.plan_hash,
                  modem_commit=MODEM,patch_sha256=PATCH,binaries=spec.binaries)
    need(all(r[k]==v for k,v in fields.items()),"plan, input or binary drift")
    need(r["host"]["machine"] in ("arm64","aarch64"),"architecture")
    sig = r["signal"]
    for k in ("audio_sha256","clean_sha256"):
        need(re.fullmatch("[0-9a-f]{64}",sig[k]),"waveform hash")
    clean = task["kind"]=="clean"
    need((sig["audio_sha256"]==sig["clean_sha256"])==clean and ("channel" in sig)!=clean,"channel")
    if not clean:
        ch = sig["channel"]
        need(float(ch["snr_db"])==task["snr_db"] and
             ch["paths"]==("2" if task["kind"]=="fading" else "0"),"channel settings")
    obs = r["observations"]
    need([[o["profile"],o["cell"]] for o in obs]==task["observations"],"missing, repeated or unplanned cell")
    for o in obs:
        size,h = o["delivered_bytes"],o["delivered_sha256"]
        need(type(size) is int and size>=0 and re.fullmatch("[0-9a-f]{64}",h),"delivery identity")
        need((size==0)==(h==sha(b"")),"empty digest")
        need(o["exact"] is (h==fields["payload_sha256"] and size==len(msg)),"exact label")
        need(type(o["complete"]) is bool and type(o["accepted"]) in (bool,type(None)),"verdict types")
        need(type(o["fallbacks"]) is int and o["fallbacks"]>=0,"fallback count")
        if r["task_id"]==spec.lib.SMOKE:
            need(o["exact"] and o["complete"] and o["mode"]=="2400S","smoke failure")
    return (sig["clean_sha256"],sig["audio_sha256"],sig["frames"],r["payload_sha256"])


def join(spec, records):
    seen, waves, groups = set(), {}, defaultdict(dict)
    for r in records:
        identity = check_row(spec,r)
        task,name = r["task_id"],r["input"]
        need(task not in seen,"duplicate accepted task")
        seen.add(task)
        if task==spec.lib.SMOKE:
            continue
        need(waves.setdefault(name,identity)==identity,"split waveform mismatch")
        for o in r["observations"]:
            group = groups[name,o["profile"]]
            need(o["cell"] not in group,"duplicate observation")
            group[o["cell"]]=o
    need(seen==set(spec.tasks) and set(waves)==set(spec.rows),"incomplete ledger")
    need(sum(map(len,groups.values()))==spec.size,"unmatched observations")
    return groups


def verified(spec, root, manifest):
    m = json.loads(manifest.read_bytes(),object_pairs_hook=unique)
    need(m["request"]==spec.request and set(m["accepted"])==set(spec.tasks),"accepted set or request")
    files = sorted(root.rglob("result.json"))
    need(len(files)==len(spec.tasks),"unexpected number of receipts")
    for path in files:
        receipt = path.with_name("receipt.sha256")
        need(not path.is_symlink() and not receipt.is_symlink(),"symlink")
        data = path.read_bytes()
        r = json.loads(data,object_pairs_hook=unique)
        need(data==spec.lib.encode(r) and receipt.read_bytes()==(sha(data)+"\n").encode()
             and m["accepted"].get(r["task_id"])==sha(data),"receipt or manifest mismatch")
        yield r


def wrong(o):
    return o["accepted"] is True and o["complete"] and not o["exact"]


def compare(spec, groups):
    out = defaultdict(Counter)
    for (name,p),g in sorted(groups.items()):
        row = spec.rows[name]
        pick = "short+wide+p6" if p=="MF" else "short+p6"
        for base in ("stock","short",pick):
            a = g[base]
            for c,b in g.items():
                if c==base:
                    continue
                counts = out[p,base,c,row["mode"],row["condition"]]
                both = wrong(a) and wrong(b)
                same = (a["delivered_bytes"],a["delivered_sha256"])==(b["delivered_bytes"],b["delivered_sha256"])
                counts.update(n=1,gain=int(b["exact"] and not a["exact"]),loss=int(a["exact"] and not b["exact"]),
                              new=int(wrong(b) and not wrong(a)),removed=int(wrong(a) and not wrong(b)),
                              shared=int(both),shared_bytes=int(both and same),wrong=int(wrong(b)),
                              exact_to_wrong=int(a["exact"] and wrong(b)),fallback=int(bool(b["fallbacks"])),
                              unknown=int(b["accepted"] is None),incomplete_exact=int(b["exact"] and not b["complete"]),
                              wrong_shorter=int(wrong(b) and b["delivered_bytes"]<row["bytes"]),
                              wrong_equal_length=int(wrong(b) and b["delivered_bytes"]==row["bytes"]),
                              wrong_longer=int(wrong(b) and b["delivered_bytes"]>row["bytes"]),
                              new_same_bytes=int(wrong(b) and not wrong(a) and same),
                              wrong_fallback=int(wrong(b) and bool(b["fallbacks"])))
    return {"/".join(k):dict(v) for k,v in sorted(out.items())}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pins",type=Path)
    parser.add_argument("--verified",nargs=3,metavar=("PHASE","RESULTS","TRUSTED_MANIFEST"))
    args = parser.parse_args()
    specs = {k:load(args.pins,k) for k in PINS}
    if not args.verified:
        public(*specs.values())
    else:
        phase,path,manifest = args.verified
        s = specs[phase]
        print(json.dumps(compare(s,join(s,verified(s,Path(path),Path(manifest)))),sort_keys=True))
