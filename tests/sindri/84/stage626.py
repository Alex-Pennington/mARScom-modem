#!/usr/bin/env python3
"""Instrument-only 626: hold known probes independent of data feedback."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
from file620 import build,patch
from file621 import cases,wanted,render,native,MARKER,marker_pos
from file620b import DUMP
HERE=Path(__file__).resolve().parent

def prepare(s,o):
    build(s,o)
    h=o/"htrace.cpp"
    x=patch(h.read_text(),"    // whole burst",'    fprintf(stderr,"L620PATH whole\\n");\n    // whole burst')
    x=patch(x,"    // streaming\n",'    fprintf(stderr,"L620PATH stream\\n");\n    // streaming\n')
    h.write_text(x)
    p=o/"rxtrace.cpp";x=patch(p.read_text(),"class ModemRXImpl {",DUMP+"\nclass ModemRXImpl {")
    x=patch(x,"        std::vector<uint8_t> decoded = run_codec(equalized_symbols);",r"""
        if (mode_id==ModeId::M4800S) {
            stage620b("file_raw",brain_result.data_symbols);
            stage620b("file_phase",phase_corrected);
            stage620b("file_eq",equalized_symbols);
            std::vector<soft_bit_t> sv;
            DecodeOptions actual=DecodeOptions::legacy();
            if(config_.use_snr_weighted_demapper) {
                float snr=config_.assumed_snr_db;
                if(config_.estimate_snr_from_probes)snr=codec.estimate_snr_from_probes(equalized_symbols);
                actual=DecodeOptions::snr_weighted(snr);
            }
            fprintf(stderr,"L620BFILE weighted=%d snr=%.9g\n",int(actual.use_snr_weighted_demapper),actual.snr_db);
            codec.demap_frames(equalized_symbols,0,30,codec.probe_phase_offset(equalized_symbols),actual,sv);
            if(sv.size()==2880)soft620b("file_dil",codec.block_viterbi_input(sv));
        }
        std::vector<uint8_t> decoded = run_codec(equalized_symbols);""")
    x=patch(x,"        S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);",r"""
        S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);
        if (S.mode_id==ModeId::M4800S && f0==0 && f1==30) {
            fprintf(stderr,"L620BSTREAM weighted=%d snr=%.9g\n",int(opts.use_snr_weighted_demapper),opts.snr_db);
            stage620b("stream_raw",S.data);stage620b("stream_phase",S.pcv());stage620b("stream_eq",E);
            if(soft.size()==2880)soft620b("stream_dil",S.codec->block_viterbi_input(soft));
        }""")
    p.write_text(x)
    flags=["g++","-std=c++17","-O2","-pthread","-I"+str(s),"-I"+str(s/"src")]
    subprocess.run(flags+[str(p),str(h),"-o",str(o/"rxtrace")],check=True)
    subprocess.run(flags+[str(HERE/"stage626.cpp"),"-o",str(o/"shadow")],check=True)

def allocation():
    yield from (x for x in cases() if x[0] in ("oldlower","oldwrong","oldexact"))
    for seed,snr in ((6260101,14),(6260102,16)):
        ref=wanted(seed,200)
        for level in (snr,None):
            yield f"fresh{seed}-{level}",str(seed),"4800S",ref,seed if level is not None else None,level,False,True

def analyze(o,pre,side,ref,r,i):
    p=str(pre)+"."+side
    subprocess.run([str(o/"shadow"),p],check=True)
    b=Path(p+"_shadow.bin").read_bytes();assert len(b)==2880*3
    d=Path(p+"_dil.bin").read_bytes();assert len(d)==2880
    seq=[list(b[k::3]) for k in range(3)]
    stock=[int(x>=128) for x in d]
    # Nonzero native int8 sign exactly agrees with the unquantized sign.
    assert all(not (x and stock[j]!=seq[0][j]) for j,x in enumerate(d))
    n=len(ref)*8;expected=[(x>>k)&1 for x in ref+MARKER for k in range(8)]
    output=lambda a:bytes(sum(a[8*j+k]<<k for k in range(8)) for j in range(len(ref)))
    if r["outputs"][i]["len"]==len(ref):
        assert hashlib.sha256(output(stock)).hexdigest()==r["outputs"][i]["sha"]
    out={}
    for label,seq0 in zip(("stock","dfe","phase","pilot"),[stock]+seq):
        out[label]={"errors":[j for j in range(n) if seq0[j]!=2 and seq0[j]!=expected[j]],
            "abstain":sum(x==2 for x in seq0[:n]),"marker_errors":[j-n for j in range(n,n+32) if seq0[j]!=2 and seq0[j]!=expected[j]],
            "marker_abstain":sum(x==2 for x in seq0[n:n+32])}
    out["pilot_joint_wrong"]=sorted(set(out["dfe"]["errors"])&set(out["pilot"]["errors"]))
    out["pilot_repairs"]=sorted(set(out["dfe"]["errors"])-set(out["pilot"]["errors"])-{j for j in range(n) if seq[2][j]==2})
    out["pilot_new_wrong"]=sorted(set(out["pilot"]["errors"])-set(out["dfe"]["errors"]))
    out["native_zeros"]=sum(x==0 for x in d)
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    prepare(a.source.resolve(),o)
    f=o/"fixtures";f.mkdir()
    with (o/"records.jsonl").open("x") as log:
        for case in allocation():
            tag,group,mode,ref,seed,snr,null,fresh=case
            wav,clean_sha,wav_sha=render(o/"tx",case,f);pre=o/tag
            os.environ["SINDRI_620B"]=str(pre)
            r=native(o,tag,wav,ref,True)
            plain=native(o,tag,wav,ref,False)
            assert all(r[k]==plain[k] for k in ("rc","fields","blocks","outputs"))
            same={k:Path(str(pre)+".file_"+k+".bin").read_bytes()==Path(str(pre)+".stream_"+k+".bin").read_bytes() for k in ("raw","phase","eq")}
            assert all(same.values())
            stats=[analyze(o,pre,side,ref,r,i) for i,side in enumerate(("file","stream"))]
            if tag=="oldlower":assert stats[0]["dfe"]["errors"]==[1]
            if tag=="oldwrong":assert stats[0]["dfe"]["errors"]==[467]
            row=dict(tag=tag,group=group,seed=seed,snr=snr,fresh=fresh,clean_sha=clean_sha,wav_sha=wav_sha,trace_identity=True,stage_identity=same,native=r,stats=stats)
            log.write(json.dumps(row)+"\n");log.flush()
            print(tag,[(k,len(stats[0][k]["errors"]),stats[0][k]["abstain"]) for k in ("stock","dfe","phase","pilot")],flush=True)
if __name__=="__main__":main()
