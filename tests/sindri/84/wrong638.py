#!/usr/bin/env python3
"""I17, selected and disjoint local study-pin pairs. No cluster interaction."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
import wave

from trace638 import check, sha

VARIANTS = ("stock", "short")
PROFILES = ("MF", "ML")
GROUPS = (("Q401", 160401, 260401), ("fresh1", 6380101, 6381101), ("fresh2", 6380102, 6381102))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def roster(prep, plan):
    with (prep/"base-cases.csv").open(encoding="utf-8-sig") as f:
        base = {r["base"]:r for r in csv.DictReader(f)}
    assert len(base) == 792
    rows = plan.new_cases(base)
    q, = [r for r in rows if r["replay_id"] == "V-Q401.mars.m110d_chan"]
    assert [q[k] for k in ("mode","payload_bytes","payload_seed","channel_seed")] == ["2400S",512,160401,260401]
    for k in ("spread_hz","delay_ms","target_snr_db"):
        q[k] = float(q[k])
    assert (q["spread_hz"],q["delay_ms"],q["target_snr_db"]) == (2,2,16)
    for name,ps,cs in GROUPS:
        msg = hashlib.shake_256(("m110a-c4-v1/payload/"+str(ps)).encode()).digest(512)
        bits = "".join(f"{v:08b}"[::-1] for v in msg+bytes.fromhex("d2a6a54d"))
        assert bits.find(bits[-32:]) == 4096
        for condition in ("clean","fade"):
            row = dict(q, id=name+"-"+condition, payload_seed=ps,channel_seed=cs,
                       payload_sha256=digest(msg))
            if condition == "clean":
                row.update(sim="none",condition="clean",channel_seed=0,panel="C")
            assert msg == plan.payload(row)
            yield row
    yield dict(id="null",tx="none",sim="guard",panel="N",condition="noise",channel_seed=6382101,
               payload_bytes=0,payload_sha256=digest(b""),stimulus="null",cut_samples=0)


def projection(profile, d):
    if profile == "MF":
        return {k:v for k,v in d.items() if k!="cost"}
    msgs = [{k:v for k,v in m.items() if k not in ("packets","carrier_us","close_us","chunks")}
            | {"chunks":[c[2:] for c in m["chunks"]]} for m in d["messages"]]
    return dict(messages=msgs,ends=[[e[0],*e[2:]] for e in d["ends"]],
                blocks=[[b[0],b[1],*b[4:]] for b in d["blocks"]],
                drops=d["clock"]["drops"],**{k:d[k] for k in
                ("acquired","markers","fits","cuts","forced","fallbacks","read_samples","preambles")})


def receive(root, work, receivers, profile, variant, instrument, meta):
    receivers.BIN = (root/"trace" if instrument else root)/"build/x86_64/bin"
    config = json.loads((receivers.BIN.parent/"build.json").read_text())
    for exe, expected in config["binaries"].items():
        assert sha(receivers.BIN/exe) == expected
    if instrument:
        os.environ["TRACE638"] = str(work)
    else:
        os.environ.pop("TRACE638",None)
    if profile=="MF":
        assert sha(work/"iq.cf32") == meta["adapters"][profile]
    with wave.open(str(work.parent/"audio.wav"),"rb") as f:
        pcm = f.readframes(f.getnframes())
    assert digest(pcm)==meta["pcm"]==meta["adapters"]["ML"]
    start=time.monotonic()
    with receivers.technique(variant):
        data = (receivers.mf(work,variant=="stock") if profile=="MF" else
                receivers.ml(work,pcm,variant=="stock"))
    # One short-lived Python process per invocation, including resource accounting.
    cost = resource.getrusage(resource.RUSAGE_CHILDREN)
    data["cost"] = dict(child_cpu_s=cost.ru_utime+cost.ru_stime,child_peak_kib=cost.ru_maxrss,
                        wall_s=time.monotonic()-start)
    (work/"received.json").write_text(json.dumps(data,allow_nan=False))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("prep",type=Path)
    p.add_argument("--resume",action="store_true",help="verify saved masters and reuse completed captures")
    p.add_argument("--receive",nargs=4,metavar=("DIR","PROFILE","VARIANT","BUILD"))
    a=p.parse_args()
    root, prep = a.root.resolve(),a.prep.resolve()
    assert sys.byteorder=="little" and __debug__
    os.umask(0o077)
    os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    if not a.receive:
        check(root,prep)
    sys.path[:0]=[str(prep/"study"),str(prep),str(root/"sources/mARScom-modem/conformance")]
    import numpy as np
    import plan, receivers, render, score
    assert np.__version__=="2.2.6"
    if a.receive:
        d,profile,variant,build=a.receive
        d=Path(d)
        receive(root,d,receivers,profile,variant,build=="trace",json.loads((d.parent/"input.json").read_text()))
        return
    render.TOOLS=root/"build/x86_64/bin"
    for parent in (root,root/"trace"):
        report=json.loads((parent/"build/x86_64/build.json").read_text())
        for name,h in report["binaries"].items():
            assert sha(parent/"build/x86_64/bin"/name)==h
        assert len(subprocess.check_output([parent/"build/x86_64/geometry"]).splitlines())==10
    rows=list(roster(prep,plan))
    assert len(rows)==7
    dest=root/"cases"
    dest.mkdir(exist_ok=a.resume)
    for row in rows:
        folder=dest/row["id"]
        if a.resume and (folder/"input.json").is_file():
            meta=json.loads((folder/"input.json").read_text())
            assert meta["payload_sha256"]==row["payload_sha256"] and meta["rail"]==0
            assert sha(folder/"audio.wav")==meta["wav"] and sha(folder/"iq.cf32")==meta["adapters"]["MF"]
            continue
        folder.mkdir()
        wav,pcm,meta=render.master(row,plan.payload(row),folder)
        meta["adapters"]=render.adapters(wav,pcm,PROFILES,folder)
        assert meta["rail"]==0 and meta["payload_sha256"]==row["payload_sha256"]
        (folder/"input.json").write_text(json.dumps(meta,allow_nan=False))
    assert len({sha(d/"audio.wav") for d in dest.iterdir()})==7
    for name,_,_ in GROUPS:
        x,y=[json.loads((dest/(name+"-"+arm)/"input.json").read_text()) for arm in ("clean","fade")]
        assert x["clean16_sha256"]==y["clean16_sha256"]==x["wav"] and x["payload_sha256"]==y["payload_sha256"]
    # Stock and short consume exactly the same master and hard-linked IQ.
    for i,row in enumerate(rows):
        folder=dest/row["id"]
        meta=json.loads((folder/"input.json").read_text())
        for profile in PROFILES:
            for variant in (VARIANTS if i%2==0 else VARIANTS[::-1]):
                native=None
                for build in ("native","trace"):
                    d=folder/(profile+"-"+variant+"-"+build)
                    if not (a.resume and (d/"received.json").is_file()):
                        d.mkdir()
                        if profile=="MF":
                            os.link(folder/"iq.cf32",d/"iq.cf32")
                        subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),str(root),str(prep),
                                        "--receive",str(d),profile,variant,build],check=True,timeout=180)
                    received=json.loads((d/"received.json").read_text())
                    if build=="native":
                        native=projection(profile,received)
                    else:
                        assert projection(profile,received)==native, (row["id"],profile,variant,"trace mismatch")
                    assert sha(folder/"iq.cf32")==meta["adapters"]["MF"]
                    verdict=score.evaluate(profile,variant,received,plan.payload(row),row,meta["frames"])
                    (d/"score.json").write_text(json.dumps(verdict,allow_nan=False))
                    print(row["id"],profile,variant,build,
                          {k:verdict[k] for k in ("strict_exact","bytes","overlap_bit_errors","accepted",
                           "accepted_wrong","eom","candidate_active","timing_valid","timely_exact")},
                          "fallback",received.get("fallbacks"),flush=True)


if __name__=="__main__":
    main()
