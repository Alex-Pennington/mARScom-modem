#!/usr/bin/env python3
"""Bounded public synthetic #84 4800S case diagnosis; see file620-plan.md."""
import argparse
import array
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys

PIN="b27729a2a157c06c3eaf627c3638b86887f6d7db"

def patch(text,old,new):
    if text.count(old)!=1:raise ValueError("source match not unique: "+old)
    return text.replace(old,new)

def build(s,o):
    f=["g++","-std=c++17","-O2","-pthread","-I"+str(s),"-I"+str(s/"src")]
    tx=[str(s/"api/modem_tx.cpp"),str(s/"test/tx/modem_tx_wav.cpp")]
    rx=s/"api/modem_rx.cpp";h=s/"test/rx/stream_vs_whole.cpp"
    subprocess.run(f+tx+["-o",str(o/"tx")],check=True)
    subprocess.run(f+[str(rx),str(h),"-o",str(o/"rx")],check=True)
    x=rx.read_text()
    x=patch(x, '        Samples samples(buffer.begin() + cut, buffer.end());',
              '        Samples samples(buffer.begin() + cut, buffer.end());\n'
              '        fprintf(stderr,"L620FILE cut=%zu input=%zu\\n",cut,buffer.size());')
    x=patch(x,'        judge(result, decoded, eom_bit, mode_cfg, mode_id, block_frames_, sig, whole, blocks_seen,',
              '        fprintf(stderr,"L620FILECODE phase=%d syms=%zu start=%d afc=%.9g\\n",codec.probe_phase_offset(equalized_symbols),equalized_symbols.size(),brain_result.start_sample,freq_offset_hz);\n'
              '        judge(result, decoded, eom_bit, mode_cfg, mode_id, block_frames_, sig, whole, blocks_seen,')
    x=patch(x,'        result.quality_threshold_db = quality_threshold_db(mode_id);\n        // Every interleaver',
              '        fprintf(stderr,"L620JUDGE eom=%ld span=%d eq_symbols=%zu frames=%zu derr=%.17g dref=%.17g\\n",eom_bit,span,equalized_symbols.size(),probe_frames.size(),dfe_err,dfe_ref);\n'
              '        result.quality_threshold_db = quality_threshold_db(mode_id);\n        // Every interleaver')
    x=patch(x,'        S.phase = StreamState::Phase::DATA;\n    }\n\n    void report_sync',
              '        fprintf(stderr,"L620STREAM cut=%zu start=%d afc=%.9g\\n",S.cut,S.br.start_sample,S.afc_offset);\n'
              '        S.phase = StreamState::Phase::DATA;\n    }\n\n    void report_sync')
    x=patch(x,'        if (S.phase_offset < 0) S.phase_offset = S.codec->probe_phase_offset(E);',
              '        if (S.phase_offset < 0) S.phase_offset = S.codec->probe_phase_offset(E);\n'
              '        fprintf(stderr,"L620STREAMCODE f0=%zu f1=%zu phase=%d syms=%zu\\n",f0,f1,S.phase_offset,E.size());')
    x=patch(x,'        stream_records(decode_locked(S.raw));',
              '        fprintf(stderr,"L620FALLBACK raw=%zu\\n",S.raw.size());\n        stream_records(decode_locked(S.raw));')
    (o/"rxtrace.cpp").write_text(x)
    t=h.read_text()
    t=patch(t,'    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;',
              '    for (const auto* a : {&w,&s}) fprintf(stderr,"L620RESULT mode=%d eom_sequence=%d q=%.9g qmin=%.9g qt=%.9g bqt=%.9g snr=%.9g foff=%.9g d1=%d d2=%d countdown=%d acq_mp=%d acq_later=%d fec_count=%zu\\n",int(a->mode),int(a->eom_sequence),a->quality_db,a->block_quality_min_db,a->quality_threshold_db,a->block_quality_threshold_db,a->snr_db,a->freq_offset_hz,a->d1,a->d2,a->countdown,int(a->acq_multipath),a->acq_later_frame,a->block_fec_mismatches.size());\n'
              '    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;')
    (o/"htrace.cpp").write_text(t)
    subprocess.run(f+[str(o/"rxtrace.cpp"),str(o/"htrace.cpp"),"-o",str(o/"rxtrace")],check=True)

def decode(o,tag,wav,payload,chunk,trace):
    ex="rxtrace" if trace else "rx"
    prefix=o/f"{tag}-{chunk}-{ex}"
    c=[str(o/ex),"--chunk",str(chunk),"--expect",str(o/"payload"),"--dump",str(prefix),str(wav)]
    r=subprocess.run(c,capture_output=True,text=True,timeout=120)
    if r.returncode not in (0,1):raise RuntimeError(r.stderr)
    (Path(str(prefix)+".log")).write_text(r.stdout+r.stderr)
    line,=[l for l in r.stdout.splitlines() if l.startswith("file=")]
    row=dict(x.split("=",1) for x in ("whole_ok="+line.split(" whole_ok=")[1]).split())
    for key in ("cpu_whole","cpu_stream"):row.pop(key)
    outputs=[]
    for path in ("whole","stream"):
        d=Path(str(prefix)+f".{path}.bin").read_bytes()
        bit_errors=[8*i+k for i,(a,b) in enumerate(zip(d,payload)) for k in range(8) if (a^b)&(1<<k)]
        outputs.append(dict(sha=hashlib.sha256(d).hexdigest(),len=len(d),
                            bit_errors=bit_errors,missing_bits=8*max(0,len(payload)-len(d)),
                            extra_bits=8*max(0,len(d)-len(payload))))
    return dict(rc=r.returncode,fields=row,blocks=[l for l in r.stdout.splitlines() if l.startswith("  block ")],
                outputs=outputs,trace=[l for l in r.stderr.splitlines() if l.startswith("L620")])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    o=a.out.resolve();o.mkdir(parents=True,exist_ok=False);s=a.source.resolve()
    assert sys.byteorder=="little"
    build(s,o)
    payload=(b'DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 '*4)[:200]
    (o/"payload").write_bytes(payload)
    raw=o/"tx.wav";subprocess.run([str(o/"tx"),"--mode","4800S","--lead","0.5","--tail","1.0",str(o/"payload"),str(raw)],check=True,capture_output=True)
    data=raw.read_bytes()
    assert data[:4]==b"RIFF" and data[36:40]==b"data"
    samples=array.array("h",data[44:])
    arms=[("target",173395,16,[1919,480,4096]),("lower",173395,14,[1919]),("higher",173395,18,[1919]),
          *[(f"fresh{i}",6200100+i,16,[1919]) for i in range(1,5)],("clean",None,None,[1919])]
    with (o/"records.jsonl").open("x") as f:
        for tag,seed,level,chunks in arms:
            wav=o/f"{tag}.wav"
            if seed is None:wav.write_bytes(data)
            else:
                rng=random.Random(seed);sigma=7000*(8/10**(level/10))**0.5
                noisy=array.array("h",(max(-32768,min(32767,round(x+rng.gauss(0,sigma)))) for x in samples))
                wav.write_bytes(data[:44]+noisy.tobytes())
            for chunk in chunks:
                r=decode(o,tag,wav,payload,chunk,True)
                if tag in ("target","clean"):
                    plain=decode(o,tag,wav,payload,chunk,False)
                    r["trace_identity"]=all(r[k]==plain[k] for k in ("rc","fields","blocks","outputs"))
                    assert r["trace_identity"]
                r.update(tag=tag,chunk=chunk,seed=seed,snr=level,
                         wav_sha256=hashlib.sha256(wav.read_bytes()).hexdigest(),
                         clean_sha256=hashlib.sha256(data).hexdigest())
                f.write(json.dumps(r)+"\n");f.flush()
                print(tag,chunk,r["fields"],r["outputs"],flush=True)
if __name__=="__main__":main()
