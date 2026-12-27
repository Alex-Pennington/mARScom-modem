#!/usr/bin/env python3
"""Native 75L committed-path vs terminal max-log, distinct targeted and fresh envelope cases."""
import argparse,json,os,struct,subprocess
from pathlib import Path
from audit617 import audit
from trace617 import KV

PIN="c742cd545d02e58e4d5e42a8aeceaa887a60440d"
OLD=((11499,10083),(11524,10070))
FRESH=((6230101,-28),(6230102,-30))
ORIGINAL="        if (!std::isnan(o.voice_sir)) add_scaled(y, speech_like(y.size(), ir), ps, o.voice_sir);"
OVERLAY=r'''
        auto hash623=[](const std::vector<double>& v) {
            uint64_t h=14695981039346656037ULL;
            for(double a:v){uint64_t u;std::memcpy(&u,&a,8);
                for(int i=0;i<8;i++){h^=(u>>(8*i))&255;h*=1099511628211ULL;}}
            return (unsigned long long)h;
        };
        fprintf(stderr,"L623BASE hash=%016llx ps=%.17g size=%zu\n",hash623(y),ps,y.size());
        if(!std::isnan(o.voice_sir)){
            auto v=speech_like(y.size(),ir);
            auto original=hash623(v);
            if(std::getenv("SINDRI_ENVELOPE623")){
                // Slow amplitude modulation of existing synthetic speech; same
                // draw, no placement/crop or decode-directed changes.
                for(size_t j=0;j<v.size();j++)v[j]*=1.0+.65*std::cos(2*3.14159265358979323846*1.25*j/FS);
            }
            fprintf(stderr,"L623VOICE original=%016llx actual=%016llx power=%.17g\n",original,hash623(v),mean_power(v));
            add_scaled(y,v,ps,o.voice_sir);
        }
        fprintf(stderr,"L623MIX hash=%016llx\n",hash623(y));
'''
KEYS=("seed","bits","err","success","eom","exact","sync","mode","quality_db","snr_db","foff","err_msg")
def pairs(line):return {k:v.strip('"') for k,v in KV.findall(line)}
def build(s,o):
    flags=["g++","-std=c++17","-O2","-fno-fast-math","-ffp-contract=off","-D_USE_MATH_DEFINES","-pthread","-I"+str(s/"src"),"-I"+str(s)]
    p=s/"test/m75/ber.cpp";x=p.read_text()
    assert x.count(ORIGINAL)==1
    h=o/"ber.cpp";h.write_text(x.replace(ORIGINAL,OVERLAY))
    subprocess.run(flags+[str(s/"api/modem_tx.cpp"),str(s/"api/modem_rx.cpp"),str(h),"-o",str(o/"ber")],check=True)
    subprocess.run(flags+[str(Path(__file__).with_suffix(".cpp")),"-o",str(o/"path")],check=True)
def row(o,seed,arm,sir):
    env={k:v for k,v in os.environ.items() if not k.startswith(("SINDRI_","M75_","M110_"))}
    c=[str(o/"ber"),"--mode","75L","--bytes","450","--snr","10","--seeds",f"{seed}:{seed}","-v"]
    if arm!="clean":c+=["--voice",str(sir)]
    if arm=="envelope":env["SINDRI_ENVELOPE623"]="1"
    tr=o/f"{seed}-{arm}.bin"
    r=subprocess.run(c+["--trace",str(tr)],env=env,check=True,text=True,capture_output=True,timeout=120)
    (o/f"{seed}-{arm}.log").write_text(r.stdout+r.stderr)
    native=pairs(next(l for l in r.stdout.splitlines() if l.startswith("seed=")))
    logs=[pairs(l) for l in r.stderr.splitlines() if l.startswith("L623")]
    seed_before,success,n,nt=struct.unpack_from("<iiii",tr.read_bytes())
    assert seed_before==seed and success==int(native["success"])
    # Scored native extent must match the complete payload + marker + flush;
    # retain nonmatching/missing native observations rather than imputing path scores.
    if n!=nt or n!=7552 or native["eom"]!="1":
        return dict(seed=seed,arm=arm,sir=sir,native=native,path=None,
                    path_missing=dict(n=n,nt=nt,reason="no matching true scored extent"),logs=logs)
    path=subprocess.check_output([str(o/"path"),str(tr)],text=True,timeout=30)
    assert path.splitlines()[0]=="UNIT terminated brute-force 16/16"
    k=next(l for l in path.splitlines() if l.startswith("PATH ")).split()[1:]
    names="seed n terminal finite_diff gap negative tied changed native_errors global_errors wrong_neg wrong_tied wrong_pos min_margin min_wrong max_wrong u native_eom global_eom".split()
    vals={n:float(v) for n,v in zip(names,k)}
    assert len(names)==len(k) and vals["seed"]==seed
    if native["eom"]=="1" and native["bits"]=="3600" and int(native["err"])<3600:
        assert int(native["err"])==vals["native_errors"] and vals["native_eom"]==3600
    return dict(seed=seed,arm=arm,sir=sir,native=native,path=vals,logs=logs)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    by={r["seed"]:r for r in audit(a.root)["voice_sir_m25"]}
    build(a.source.resolve(),o)
    with (o/"records.jsonl").open("x") as f:
        def save(r):
            f.write(json.dumps(r)+"\n");f.flush();print(r["seed"],r["arm"],r["native"]["success"],r["path"],flush=True)
        for t,c in OLD:
            for i,kind in ((t,"old_wrong"),(c,"old_exact")):
                r=row(o,i,"full",-25);r["kind"]=kind
                assert all(r["native"][k]==str(by[i][k]) for k in KEYS)
                r["record_match"]=True;save(r)
        for seed,sir in FRESH:
            g=[]
            for arm in ("clean","full","envelope"):
                r=row(o,seed,arm,sir);r["kind"]="fresh";g.append(r);save(r)
            assert g[0]["logs"][0]==g[1]["logs"][0]==g[2]["logs"][0]
            assert g[1]["logs"][1]["original"]==g[2]["logs"][1]["original"]
            assert g[1]["logs"][1]["actual"]!=g[2]["logs"][1]["actual"]
            assert len({r["logs"][-1]["hash"] for r in g})==3
if __name__=="__main__":main()
