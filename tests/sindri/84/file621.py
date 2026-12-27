#!/usr/bin/env python3
"""Frozen native 4800S sign preservation paired test in disposable source copies."""
import argparse
import array
import hashlib
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
from file620 import PIN, build, decode, patch

HERE=Path(__file__).resolve().parent
MARKER=bytes.fromhex("d2a6a54d")
MODE={"4800S":13,"75L":2,"600S":7,"1200S":9,"2400S":11}
OLD=(b"DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 "*4)[:200]
TARGET_SHA="bb80af9a3a8caeb35b4b066f2a26b4b446daa15c738a00a505890b6cb2ef49ab"
CLEAN_SHA="36c69ab2a57cecc1752736dc53716a165ceb81fd3c1121b9d9b6eb4c8a1fa660"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def marker_pos(data):
    x=int.from_bytes(data,"little"); m=int.from_bytes(MARKER,"little")
    return next((i for i in range(8*len(data)-31) if (x>>i)&0xffffffff==m),-1)

def wanted(seed,n):
    # Independent deterministic payload RNG, never conditioned on decode result.
    r=random.Random(seed ^ 0x6215A17)
    while True:
        d=r.randbytes(n)
        if marker_pos(d+MARKER)==8*n:
            return d

def cases():
    # Each tuple: tag, group, mode, wanted, noise seed, nominal noise dB, null, independent.
    for tag,seed,snr in (("target",173395,16),("oldwrong",6200104,16),("oldexact",6200101,16),
                         ("oldclean",None,None),("oldlower",173395,14)):
        yield tag,"legacy","4800S",OLD,seed,snr,False,False
    for i in range(12):
        seed=6210101+i
        d=wanted(seed,200+(37*i)%201)
        for nominal in (14+2*(i//4),None):
            yield f"fresh{seed}-{nominal}",str(seed),"4800S",d,seed if nominal is not None else None,nominal,False,True
    for i,(mode,n,nominal) in enumerate((("75L",32,-4),("600S",64,0),("1200S",96,5),("2400S",128,9))):
        seed=6210201+i; d=wanted(seed,n)
        for level in (nominal,None):
            yield f"coded{seed}-{level}",str(seed),mode,d,seed if level is not None else None,level,False,True
    for seed,snr in ((6210301,14),(6210302,16)):
        yield f"null{seed}",str(seed),"4800S",wanted(seed,256),seed,snr,True,True

def render(tx,case,root):
    tag,group,mode,ref,seed,nominal,null,fresh=case
    path=root/tag; path.mkdir()
    (path/"input.bin").write_bytes(ref)
    clean=path/"clean.wav"
    subprocess.run([str(tx),"--mode",mode,"--lead","0.5","--tail","1.0",str(path/"input.bin"),str(clean)],check=True,capture_output=True)
    data=clean.read_bytes()
    assert data[:4]==b"RIFF" and data[36:40]==b"data"
    if tag=="target": assert sha(data)==CLEAN_SHA
    if seed is None:
        wav=data
    else:
        rng=random.Random(seed); sigma=7000*(8/10**(nominal/10))**.5
        x=array.array("h",data[44:])
        y=array.array("h",(max(-32768,min(32767,round((0 if null else v)+rng.gauss(0,sigma)))) for v in x))
        wav=data[:44]+y.tobytes()
    if tag=="target": assert sha(wav)==TARGET_SHA
    out=path/"input.wav";out.write_bytes(wav)
    return out,sha(data),sha(wav)

def build621(source,out):
    build(source,out)
    # Distinguish file/stream judge events even when either path declines before judge.
    h=out/"htrace.cpp"
    code=h.read_text()
    code=patch(code,"    // whole burst","    fprintf(stderr,\"L620PATH whole\\n\");\n    // whole burst")
    code=patch(code,"    // streaming\n","    fprintf(stderr,\"L620PATH stream\\n\");\n    // streaming\n")
    h.write_text(code)
    subprocess.run(["g++","-std=c++17","-O2","-pthread","-I"+str(source),"-I"+str(source/"src"),
                    str(out/"rxtrace.cpp"),str(h),"-o",str(out/"rxtrace")],check=True)

def native(o,tag,wav,payload,trace):
    (o/"payload").write_bytes(payload)
    r=decode(o,tag,wav,payload,1919,trace)
    log=(o/f"{tag}-1919-{'rxtrace' if trace else 'rx'}.log").read_text()
    fields=dict(t.split("=",1) for t in next(s for s in log.splitlines() if s.startswith("file=")).split())
    r["cpu"]=[float(fields["cpu_whole"]),float(fields["cpu_stream"])]
    if trace:
        judgments={"whole":[],"stream":[]}
        stage=None
        for line in r["trace"]:
            if line.startswith("L620PATH"): stage=line.split()[1]
            if line.startswith("L620JUDGE"): judgments[stage].append(int(line.split("eom=")[1].split()[0]))
        results=[dict(pair.split("=",1) for pair in s.split()[1:]) for s in r["trace"] if s.startswith("L620RESULT")]
        assert len(results)==2
        r["mode"]=[int(s["mode"]) for s in results]
        r["sequence"]=[int(s["eom_sequence"]) for s in results]
        r["judge_bits"]=judgments
        r["fallback"]=any(s.startswith("L620FALLBACK") for s in r["trace"])
    return r

def classify(r,i,ref,mode,null):
    f=r["fields"]; path=("whole","stream")[i]; p=r["outputs"][i]
    success=f[path+"_ok"]=="1"
    eom=f[path+"_eom"]=="1" and r["sequence"][i]==1
    markers=r["judge_bits"][path]
    marker=markers[-1] if markers else None
    if null: return "false" if success or eom else "null"
    if not success: return "miss"
    exact=(eom and r["mode"][i]==MODE[mode] and p["sha"]==sha(ref)
           and (marker==8*len(ref) if mode=="4800S" else marker is None or marker==8*len(ref)))
    return "exact" if exact else "wrong"

def noncost(r):
    return {k:v for k,v in r.items() if k!="cpu"}

def summarize(rows):
    counts={}
    fail=[]
    for path in ("file","stream"):
        for cohort in ("legacy","fresh4800","coded","null"):
            selected=[r for r in rows if r["cohort"]==cohort]
            pairs=[r["outcomes"][path] for r in selected]
            n={}
            for a,b in pairs: n[a+"->"+b]=n.get(a+"->"+b,0)+1
            counts[path+"/"+cohort]=n
            for row,(a,b) in zip(selected,pairs):
                if (a=="exact" and b!="exact") or (a!="wrong" and b=="wrong") or (a!="false" and b=="false"):
                    fail.append([path,row["tag"],a,b])
    for r in rows:
        if r["cohort"]=="null":
            for p in ("whole","stream"):
                a,b=(x["fields"][p+"_eom"] for x in (r["stock"],r["candidate"]))
                if a=="0" and b=="1": fail.append(["new_null_eom",r["tag"],p])
        for i,p in enumerate(("whole","stream")):
            a,b=(x["judge_bits"][p] for x in (r["stock"],r["candidate"]))
            if r["cohort"]!="null" and b and b[-1]>=0 and b[-1]!=8*r["length"] and (not a or a[-1]<0 or a[-1]!=b[-1]):
                fail.append(["new_wrong_marker",r["tag"],p,a,b])
        if r["cohort"]=="coded" and not r["noncost_identity"]:
            fail.append(["coded_native",r["tag"],"changed"])
    gains=sum(r["outcomes"][p]==["wrong","exact"] or r["outcomes"][p]==["miss","exact"]
              for r in rows if r["cohort"]=="fresh4800" and r["snr"] is not None for p in ("file","stream"))
    return {"counts":counts,"integrity_failures":fail,"independent_noisy_path_exact_gains":gains,
            "preliminary_pass":bool(gains and not fail)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    assert sys.byteorder=="little"
    stock=a.source.resolve();candidate=o/"candidate-source"
    shutil.copytree(stock,candidate)
    subprocess.run(["patch","-p1","--fuzz=0","--batch","-i",str(HERE/"sign621.patch")],cwd=candidate,check=True)
    u=o/"unit";subprocess.run(["g++","-std=c++17","-O2","-I"+str(candidate/"src"),str(HERE/"sign621.cpp"),"-o",str(u)],check=True)
    unit=subprocess.check_output([str(u)],text=True);print(unit,flush=True);(o/"unit.txt").write_text(unit)
    arms=[o/"stock",o/"candidate"]
    for s,d in zip((stock,candidate),arms):
        d.mkdir();build621(s,d)
    fixtures=o/"fixtures";fixtures.mkdir()
    rows=[]
    with (o/"records.jsonl").open("x") as log:
        for j,case in enumerate(cases()):
            tag,group,mode,ref,seed,snr,null,fresh=case
            wav,clean_sha,wav_sha=render(arms[0]/"tx",case,fixtures)
            if tag=="oldclean": assert wav_sha==CLEAN_SHA
            order=(0,1) if j%2==0 else (1,0)
            r=[None,None]
            for k in order:
                r[k]=native(arms[k],tag,wav,ref,True)
                if tag in ("target","oldclean"):
                    plain=native(arms[k],tag,wav,ref,False)
                    assert all(r[k][key]==plain[key] for key in ("rc","fields","blocks","outputs"))
            assert sha(wav.read_bytes())==wav_sha
            outcomes={p:[classify(x,i,ref,mode,null) for x in r] for i,p in enumerate(("file","stream"))}
            cohort="null" if null else "coded" if mode!="4800S" else "fresh4800" if fresh else "legacy"
            row=dict(tag=tag,group=group,mode=mode,snr=snr,seed=seed,cohort=cohort,length=len(ref),
                     reference_sha=sha(ref),clean_sha=clean_sha,wav_sha=wav_sha,order=order,
                     outcomes=outcomes,noncost_identity=noncost(r[0])==noncost(r[1]),stock=r[0],candidate=r[1])
            rows.append(row);log.write(json.dumps(row)+"\n");log.flush()
            print(tag,outcomes,[[len(d["bit_errors"]) for d in x["outputs"]] for x in r],flush=True)
    summary=summarize(rows)
    (o/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2),flush=True)

if __name__=="__main__": main()
