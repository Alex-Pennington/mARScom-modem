#!/usr/bin/env python3
"""WID0 actual branch/eligibility trace; no receiver policy modification."""
import argparse,json,os,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import local622 as p
import recovery603 as rec
import timing599 as t
from benefit607 import analyze

def build(root,o):
    rec.build(root,o,None)
    f=o/"source/m110d/appd_walsh.h"
    s=f.read_text()
    for old,new in [
        ("        if (pos + (long)nsym * kWalshLen > in.max_sym) { r.end_by_input = true; break; }",
        """        if (pos + (long)nsym * kWalshLen > in.max_sym) {
            if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"E627 input %ld %d %zu\\n",pos,r.blocks_decoded,pending.size());
            r.end_by_input = true; break; }"""),
        ("        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;",
        """        if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"B627 %ld %.17g %d %d %d %zu %d %d %d\\n",
            bi595,bq,alt_wins,int(weak_block),r.blocks_decoded,pending.size(),int(recovery_delay_measured),recovery_delay,
            int(!weak_block && bq < .32 && ip->input_bits==40 && alt_wins));
        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) {
            if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"E627 weak_entry %ld %d %zu\\n",pos,r.blocks_decoded,pending.size());
            break;
        }"""),
        ("        if (weak_block && v != refined) break;",
        """        if (weak_block && v != refined) {
            if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"E627 weak_disagree %ld %d %zu\\n",pos,r.blocks_decoded,pending.size());
            break;
        }"""),
        ("            pending_quality = bq;\n            continue;",
        """            pending_quality = bq;
            if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"P627 %ld %d %zu\\n",bi595,r.blocks_decoded,pending.size());
            continue;"""),
        ("        if (walsh_find_eom(outbits, r)) break;",
        """        if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"K627 %ld %d %zu\\n",bi595,r.blocks_decoded,outbits.size());
        if (walsh_find_eom(outbits, r)) {
            if(std::getenv("SINDRI_EXIT627"))std::fprintf(stderr,"E627 eom %ld %d %zu\\n",pos,r.blocks_decoded,pending.size());
            break;
        }""")]:
        s=t.b.once(s,old,new)
    f.write_text(s)
    subprocess.run(["g++","-std=c++17","-O2","-ffp-contract=off","-pthread","-DM110D_WALSH_FING_THR=2.0",
        "-I"+str(o/"source"),str(o/"source/probe.cpp"),"-o",str(o/"probe")],check=True)

def evaluate(probe,wave,bits):
    # Inherited 603 output and traces verified, separate new trace on/off.
    row,state,h=analyze(probe,wave,bits)
    env={k:v for k,v in os.environ.items() if not k.startswith("SINDRI_")}
    env.update(SINDRI_CARRY595="1",SINDRI_CARRY_FRESH595="1",SINDRI_REC603="1")
    a=subprocess.run([probe,wave],env=env,check=True,capture_output=True,text=True)
    env["SINDRI_EXIT627"]="1"
    b=subprocess.run([probe,wave],env=env,check=True,capture_output=True,text=True)
    tags=("B627 ","P627 ","K627 ","E627 ")
    assert a.stdout==b.stdout and a.stderr.splitlines()==[l for l in b.stderr.splitlines() if not l.startswith(tags)]
    blocks=[];events=[]
    for l in b.stderr.splitlines():
        z=l.split()
        if not z:continue
        if z[0]=="B627":
            i=int(z[1]);q=float(z[2]);alt,weak,decoded,pending,measured,delay,gate=map(int,z[3:])
            assert bool(weak)==(q<.25) and bool(gate)==(q>=.25 and q<.32 and alt)
            blocks.append(dict(block=i,q=q,alt=alt,weak=weak,decoded=decoded,pending=pending,measured=measured,delay=delay,gate=gate))
        elif z[0] in ("P627","K627","E627"):events.append(z)
    if blocks:assert sum(e[0]=="E627" for e in events)==1
    row.update(blocks=blocks,events=events,new_trace_identity=True)
    return row,state,h

def groups():
    yield (*p.PANEL[-1],False)
    yield (6270101,-12,10.5,.65,None,True)
    yield (6270102,-13,12.75,.75,None,True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",required=True,type=Path);ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False);build(a.root.resolve(),o)
    probe=o/"probe";env={k:v for k,v in os.environ.items() if not k.startswith("SINDRI_")}
    with (o/"records.jsonl").open("x") as log:
        for seed,snr,lag,amp,db,fresh in groups():
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/"bits").write_text("".join(map(str,bits)))
                subprocess.run([probe,"tx",d/"bits",d/"tx"],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/"tx",dtype=np.float64);e=amp*p.delay(x,lag);power=np.mean(x[1920:-1920]**2)
                n=rng.normal(0,np.sqrt(power*10**(-snr/10)),len(x));y=x+e+n
                arms={"base":y,"clean":x+e+n*10**(-6/20)}
                if fresh:arms["null"]=n
                else:
                    on=len(x)-1920-6*p.WORD+4*p.SPS;z=np.zeros_like(x);z[on:on+p.PULSE_LEN]=p.interference(seed,power,db);arms["target"]=y+z
                for arm,w in arms.items():
                    w.tofile(d/"wave");row,state,h=evaluate(probe,d/"wave",bits)
                    row.update(seed=seed,arm=arm,fresh=fresh,wave_sha=p.digest(w),direct_sha=p.digest(x),noise_sha=p.digest(n))
                    if not fresh:
                        assert row["exact"]==(arm=="clean")
                        if arm!="clean":
                            assert not row["eom"] and row["errors"][0]==[19,0,0]
                            # carry595.errors may return tuple, normalize exact prior evidence.
                            assert list(row["errors"][1])==([18,19,19] if arm=="base" else [20,14,14])
                    log.write(json.dumps(row,default=lambda z:z.item())+"\n");log.flush()
                    print(seed,arm,row["exact"],row["eom"],row["blocks"],row["events"][-2:],flush=True)
if __name__=="__main__":main()
