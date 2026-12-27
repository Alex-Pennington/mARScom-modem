#!/usr/bin/env python3
"""Locate actual 4800S same-waveform prefix divergence, no RX policy changes."""
import argparse
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path
import file620 as prev

DUMP=r"""
static void stage620b(const char* label, const std::vector<complex_t>& v) {
    const char* p=std::getenv("SINDRI_620B");
    if(!p)return;
    const size_t n=std::min<size_t>(1440,v.size());
    std::ofstream f(std::string(p)+"."+label+".bin",std::ios::binary);
    for(size_t k=0;k<n;k++){float a=v[k].real(),b=v[k].imag();
        f.write(reinterpret_cast<const char*>(&a),sizeof a);f.write(reinterpret_cast<const char*>(&b),sizeof b);}
}
static void soft620b(const char* label,const std::vector<soft_bit_t>& v) {
    const char* p=std::getenv("SINDRI_620B");
    if(!p)return;
    std::ofstream f(std::string(p)+"."+label+".bin",std::ios::binary);
    const size_t n=std::min<size_t>(2880,v.size());
    f.write(reinterpret_cast<const char*>(v.data()),n);
}
"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--prior",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    s=a.source.resolve();prior=a.prior.resolve();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    x=(prior/"rxtrace.cpp").read_text()
    x=prev.patch(x,"class ModemRXImpl {",DUMP+"\nclass ModemRXImpl {")
    x=prev.patch(x,"        std::vector<uint8_t> decoded = run_codec(equalized_symbols);",r"""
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
            soft620b("file_soft",sv);
            if(sv.size()==2880)soft620b("file_dil",codec.block_viterbi_input(sv));
        }
        std::vector<uint8_t> decoded = run_codec(equalized_symbols);""")
    x=prev.patch(x,"        S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);",r"""
        S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);
        if (S.mode_id==ModeId::M4800S && f0==0 && f1==30) {
            fprintf(stderr,"L620BSTREAM weighted=%d snr=%.9g\n",int(opts.use_snr_weighted_demapper),opts.snr_db);
            stage620b("stream_raw",S.data);
            stage620b("stream_phase",S.pcv());
            stage620b("stream_eq",E);
            soft620b("stream_soft",soft);
            if(soft.size()==2880)soft620b("stream_dil",S.codec->block_viterbi_input(soft));
        }""")
    (o/"rxtrace620b.cpp").write_text(x)
    subprocess.run(["g++","-std=c++17","-O2","-pthread","-I"+str(s),"-I"+str(s/"src"),
                    str(o/"rxtrace620b.cpp"),str(prior/"htrace.cpp"),"-o",str(o/"rxtrace")],check=True)
    (o/"payload").write_bytes((prior/"payload").read_bytes())
    payload=(o/"payload").read_bytes()
    lookup={r["tag"]:r for r in map(json.loads,(prior/"records.jsonl").read_text().splitlines()) if r["chunk"]==1919}
    with (o/"results.jsonl").open("x") as f:
        for tag in ("target","fresh4","fresh1","clean"):
            wav=prior/f"{tag}.wav";old=lookup[tag]
            assert hashlib.sha256(wav.read_bytes()).hexdigest()==old["wav_sha256"]
            prefix=o/tag;os.environ["SINDRI_620B"]=str(prefix)
            r=prev.decode(o,tag,wav,payload,1919,True)
            assert all(r[k]==old[k] for k in ("rc","fields","blocks","outputs"))
            assert [l for l in r["trace"] if not l.startswith("L620B")]==old["trace"]
            res=dict(tag=tag,trace_identity=True,stages={},opts=[l for l in (o/f"{tag}-1919-rxtrace.log").read_text().splitlines() if l.startswith("L620B")])
            def load(side,stage):return Path(str(prefix)+f".{side}_{stage}.bin").read_bytes()
            for stage in ("raw","phase","eq"):
                a1,b1=load("file",stage),load("stream",stage)
                assert len(a1)==len(b1)==1440*8
                diff=[i for i in range(1440) if a1[i*8:i*8+8]!=b1[i*8:i*8+8]]
                da=struct.unpack("<2880f",a1);db=struct.unpack("<2880f",b1)
                res["stages"][stage]=dict(diff=len(diff),first=diff[:12],
                    max_abs=max(abs(x-y) for x,y in zip(da,db)))
            for stage in ("soft","dil"):
                a1,b1=load("file",stage),load("stream",stage)
                assert len(a1)==len(b1)==2880
                diff=[i for i in range(2880) if a1[i]!=b1[i]]
                sign=[i for i in range(2880) if (a1[i]>=128)!=(b1[i]>=128)]
                res["stages"][stage]=dict(diff=len(diff),first=diff[:24],sign_diff=len(sign),
                    payload_diff=[i for i in sign if i<1600],marker_diff=[i for i in sign if 1600<=i<1632])
                if stage=="dil":
                    bits=lambda word:bytes(sum((word[8*i+j]>=128)<<j for j in range(8)) for i in range(200))
                    assert hashlib.sha256(bits(a1)).hexdigest()==r["outputs"][0]["sha"]
                    assert hashlib.sha256(bits(b1)).hexdigest()==r["outputs"][1]["sha"]
            f.write(json.dumps(res)+"\n");f.flush();print(json.dumps(res),flush=True)
if __name__=="__main__":main()
