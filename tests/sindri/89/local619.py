#!/usr/bin/env python3
"""Research-only harness, pinned source; no receiver edits. See local619-plan.md.
Pass a fresh archive of the exact source pin and a new scratch output directory."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import struct

PIN = "c742cd545d02e58e4d5e42a8aeceaa887a60440d"
KV = re.compile(r'(\w+)=("[^"]*"|\S+)')
ORIGINAL = "        if (!std::isnan(o.voice_sir)) add_scaled(y, speech_like(y.size(), ir), ps, o.voice_sir);"
PATCH = r"""
        auto hash619 = [](const std::vector<double>& v) {
            uint64_t h = 14695981039346656037ULL;
            for (double a : v) {
                uint64_t u; static_assert(sizeof u == sizeof a, "double width");
                std::memcpy(&u,&a,sizeof u);
                for (int i=0;i<8;i++) { h ^= (u >> (8*i)) & 255; h *= 1099511628211ULL; }
            }
            return static_cast<unsigned long long>(h);
        };
        fprintf(stderr,"L619 base=%016llx lead=%zu capture=%zu signal=%zu ps=%.17g\n",
                hash619(y),lead,y.size(),sig.size(),ps);
        if (!std::isnan(o.voice_sir)) {
            const char* arm = std::getenv("SINDRI_LOCAL619");
            if (!arm) {
                const auto v=speech_like(y.size(),ir);
                fprintf(stderr,"L619VOICE segment=%016llx len=%zu onset=0 energy=%.17g\n",
                        hash619(v),v.size(),mean_power(v)*v.size());
                add_scaled(y,v,ps,o.voice_sir);
            } else {
                const bool early=std::strcmp(arm,"early")==0;
                if (!early && std::strcmp(arm,"late")!=0) usage("L619 invalid arm");
                const size_t pos=lead+(early?460800:1612800);
                const size_t edge=9600;
                auto v=speech_like(230400,ir);
                for(size_t j=0;j<v.size();j++) {
                    const size_t k=std::min(j,v.size()-1-j);
                    if(k<edge) v[j]*=0.5-0.5*std::cos(3.14159265358979323846*k/edge);
                }
                if(pos+v.size()>y.size()) usage("L619 segment outside capture");
                std::vector<double> i(y.size(),0);
                std::copy(v.begin(),v.end(),i.begin()+pos);
                fprintf(stderr,"L619VOICE segment=%016llx len=%zu onset=%zu energy=%.17g\n",
                        hash619(v),v.size(),pos,mean_power(i)*i.size());
                add_scaled(y,i,ps,o.voice_sir);
            }
        }
        fprintf(stderr,"L619MIX hash=%016llx\n",hash619(y));
"""

def build(src, out):
    x=(src/"test/m75/ber.cpp").read_text()
    if x.count(ORIGINAL)!=1:
        raise ValueError("pinned harness statement absent or ambiguous")
    (out/"ber619.cpp").write_text(x.replace(ORIGINAL,PATCH))
    flags=["g++","-std=c++17","-O2","-fno-fast-math","-ffp-contract=off",
           "-D_USE_MATH_DEFINES","-pthread","-I"+str(src/"src"),"-I"+str(src)]
    subprocess.run(flags+[str(src/"api/modem_tx.cpp"),str(src/"api/modem_rx.cpp"),
                   str(out/"ber619.cpp"),"-o",str(out/"ber")],check=True)
    subprocess.run(flags+[str(Path(__file__).with_name("clip617.cpp")),
                   "-o",str(out/"clip")],check=True)

def pairs(line):
    return {k:v.strip('"') for k,v in KV.findall(line)}

def decode(out,seed,arm,sir):
    cmd=[str(out/"ber"),"--mode","75L","--bytes","450","--snr","10",
        "--seeds",f"{seed}:{seed}","-v"]
    env={k:v for k,v in os.environ.items() if not k.startswith(("SINDRI_","M75_","M110_"))}
    if arm!="clean": cmd+=["--voice",str(sir)]
    if arm in ("early","late"):env["SINDRI_LOCAL619"]=arm
    trace=out/f"{seed}-{arm}.bin"
    cmd+=["--trace",str(trace)]
    r=subprocess.run(cmd,check=True,env=env,text=True,capture_output=True,timeout=120)
    (out/f"{seed}-{arm}.log").write_text(r.stdout+r.stderr)
    row=pairs(next(l for l in r.stdout.splitlines() if l.startswith("seed=")))
    base=pairs(next(l for l in r.stderr.splitlines() if l.startswith("L619 ")))
    mix=pairs(next(l for l in r.stderr.splitlines() if l.startswith("L619MIX ")))
    voice=next((pairs(l) for l in r.stderr.splitlines() if l.startswith("L619VOICE ")),None)
    result=dict(seed=seed,arm=arm,sir=sir,row=row,base=base,voice=voice,mix=mix)
    b=trace.read_bytes()
    s,ok,n,nt=struct.unpack_from('<iiii',b)
    assert s==seed and ok==int(row["success"]) and nt>0
    if n<=0 or n%2 or nt%2 or len(b)!=16+2*n+nt:
        result["trace_missing"]=[n,nt,len(b)]
        return result
    soft=struct.unpack_from(f"<{n}b",b,16)
    re=b[16+n:16+2*n];truth=b[16+2*n:]
    assert max(re)<=1 and max(truth)<=1
    blocks=[]
    for lo in range(0,min(n,nt),720):
        hi=min(lo+720,n,nt)
        blocks.append(dict(n=hi-lo,chosen=sum(re[j]!=truth[j] for j in range(lo,hi)),
            hard=sum(soft[j]!=0 and (soft[j]<0)!=truth[j] for j in range(lo,hi)),
            saturated=sum(abs(soft[j])==127 for j in range(lo,hi)),
            wrong_saturated=sum(abs(soft[j])==127 and (soft[j]<0)!=truth[j] for j in range(lo,hi))))
    result["blocks"]=blocks
    result["extent"]=[n,nt]
    replay=subprocess.run([str(out/"clip"),str(trace)],capture_output=True,text=True,check=True,timeout=30)
    clips={}
    for line in replay.stdout.splitlines():
        _,s,cap,n1,nt1,ne,te,eom,delta=line.split()
        assert [int(s),int(n1),int(nt1)]==[seed,n,nt]
        if int(cap) in (127,96):
            clips[cap]=dict(native_diff=int(ne),truth_diff=int(te),eom=int(eom),delta=int(delta))
    result["clip"]=clips
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    build(a.source.resolve(),out)
    records=[]
    with (out/"records.jsonl").open("x") as f:
        for seed in range(6190101,6190105):
            group=[]
            for arm in ("clean","full","early","late"):
                r=decode(out,seed,arm,-25 if seed<=6190102 else -28);group.append(r)
                f.write(json.dumps(r)+"\n");f.flush()
                print(seed,arm,r["row"],r.get("extent"),r.get("clip"),flush=True)
            assert all(x["base"]==group[0]["base"] for x in group)
            ev,lv=group[2]["voice"],group[3]["voice"]
            assert ev["segment"]==lv["segment"] and ev["len"]==lv["len"]=="230400"
            assert int(lv["onset"])-int(ev["onset"])==1152000
            assert float(ev["energy"])>0 and float(ev["energy"])==float(lv["energy"])
            assert len({x["mix"]["hash"] for x in group})==4
            records.extend(group)
    print("Paired input invariants passed",len(records),flush=True)
if __name__=="__main__":
    main()
