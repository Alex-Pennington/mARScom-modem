#!/usr/bin/env python3
"""Selected A84 public adverse evidence + disjoint bounded controls, no decoder policy changes."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys

PIN='b27729a2a157c06c3eaf627c3638b86887f6d7db'
MARK=''.join(str((x>>k)&1) for x in bytes.fromhex('d2a6a54d') for k in range(8))
def bits(d):return ''.join(str((x>>k)&1) for x in d for k in range(8))
def scan(b):return next((i for i in range(len(b)-31) if b[i:i+32]==MARK),-1)
def digest(d):return hashlib.sha256(d).hexdigest()
def patch(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
def build(s,o):
    f=['g++','-std=c++17','-O2','-pthread','-I'+str(s),'-I'+str(s/'src')]
    rx=s/'api/modem_rx.cpp';h=s/'test/rx/stream_vs_whole.cpp'
    def comp(files,exe):subprocess.run(f+list(map(str,files))+['-o',str(o/exe)],check=True)
    comp([s/'api/modem_tx.cpp',s/'test/tx/modem_tx_wav.cpp'],'tx')
    comp([s/'hfchansim/main.cpp'],'channel')
    comp([rx,h],'rx')
    x=rx.read_text()
    x=patch(x,'        static const uint8_t EOM_BYTES[4] = {0xD2, 0xA6, 0xA5, 0x4D};\n        auto bit',
      '''        std::fprintf(stderr,"L629CUT n=%zu bytes=",decoded.size());
        for(auto q:decoded)std::fprintf(stderr,"%02x",q);
        std::fprintf(stderr,"\\n");
        static const uint8_t EOM_BYTES[4] = {0xD2, 0xA6, 0xA5, 0x4D};
        auto bit''')
    x=patch(x,'                decoded.resize(pos / 8);\n                return static_cast<long>(pos);',
      '''                std::fprintf(stderr,"L629MARK %zu\\n",pos);
                decoded.resize(pos / 8);
                return static_cast<long>(pos);''')
    x=patch(x,'        return -1;\n    }\n\n    /**\n     * Channel symbols',
      '''        std::fprintf(stderr,"L629MARK -1\\n");
        return -1;
    }

    /**
     * Channel symbols''')
    x=patch(x,'        const size_t msg_frames = eom_bit >= 0 ? message_symbols(mode_cfg, eom_bit) / pattern : whole;',
      '''        const size_t msg_frames = eom_bit >= 0 ? message_symbols(mode_cfg, eom_bit) / pattern : whole;
        std::fprintf(stderr,"L629SPAN mode=%d eom=%ld sig=%zu whole=%zu seen=%zu msg_frames=%zu eq=%zu span=%d derr=%.17g dref=%.17g dfe=%d\\n",
          int(mode_id),eom_bit,sig,whole,blocks_seen,msg_frames,equalized_symbols.size(),span,dfe_err,dfe_ref,dfe&&dfe_err>0.0);''')
    x=patch(x,'        result.data = std::move(decoded);\n    }\n\n    /// The decodes',
      '''        std::fprintf(stderr,"L629GATE success=%d seq=%d fallback=%d quality=%.17g threshold=%.17g min=%.17g blockthreshold=%.17g acq=%d later=%d countdown=%d bytes=%zu fec=",
          result.success,result.eom_sequence,result.eom_detected&&!result.eom_sequence,result.quality_db,result.quality_threshold_db,result.block_quality_min_db,result.block_quality_threshold_db,result.acq_multipath,result.acq_later_frame,result.countdown,decoded.size());
        for(auto q:result.block_fec_mismatches)std::fprintf(stderr,"%zu,",q);
        std::fprintf(stderr," qblocks=");
        for(auto q:result.block_quality_db)std::fprintf(stderr,"%.17g,",q);
        std::fprintf(stderr,"\\n");
        result.data = std::move(decoded);
    }

    /// The decodes''')
    x=patch(x,'        stream_emit();\n    }\n\n    /// Demap frames',
      '''        stream_emit();
    }

    /// Demap frames''') # guard exact stock stream layout; no change
    x=patch(x,'        S.blocks_fed++;\n        // The EOM',
      '''        S.blocks_fed++;
        std::fprintf(stderr,"L629FEED f0=%zu f1=%zu block=%zu bits=%zu\\n",f0,f1,S.blocks_fed,S.bits.size());
        // The EOM''')
    # Native stream scan position after actual loop, before emit.
    x=patch(x,'            if (ok) S.eom_bit = static_cast<long>(S.eom_scan);\n        }',
      '''            if (ok) S.eom_bit = static_cast<long>(S.eom_scan);
        }
        std::fprintf(stderr,"L629SCAN marker=%ld bits=%zu scan=%zu\\n",S.eom_bit,S.bits.size(),S.eom_scan);''')
    (o/'rxtrace.cpp').write_text(x)
    t=h.read_text()
    t=patch(t,'        w = rx.decode(x);','        std::fprintf(stderr,"L629PATH file\\n");\n        w = rx.decode(x);')
    t=patch(t,'    ModemRX rx(cfg);\n    rx.start();','    std::fprintf(stderr,"L629PATH stream\\n");\n    ModemRX rx(cfg);\n    rx.start();')
    t=patch(t,'    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;',
      '''    for (const auto* a : {&w,&s}) std::fprintf(stderr,"L629RESULT mode=%d seq=%d detected=%d success=%d q=%.17g min=%.17g threshold=%.17g blockthreshold=%.17g d1=%d d2=%d acq=%d later=%d countdown=%d\\n",
       int(a->mode),a->eom_sequence,a->eom_detected,a->success,a->quality_db,a->block_quality_min_db,a->quality_threshold_db,a->block_quality_threshold_db,a->d1,a->d2,a->acq_multipath,a->acq_later_frame,a->countdown);
    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;''')
    (o/'htrace.cpp').write_text(t)
    comp([o/'rxtrace.cpp',o/'htrace.cpp'],'trace')
def generate(o,mode,payload,tag,seed,level):
    work=o/tag;work.mkdir()
    (work/'payload').write_bytes(payload)
    wav=work/'clean.wav'
    subprocess.run([str(o/'tx'),'--mode',mode,'--lead','0.5','--tail','1.0',str(work/'payload'),str(wav)],check=True,capture_output=True)
    data=wav.read_bytes();assert data[:4]==b'RIFF' and data[36:40]==b'data'
    inp=work/'test.wav'
    if level is None:inp.write_bytes(data)
    else:
        (work/'source').write_bytes(data[44:])
        subprocess.run([str(o/'channel'),'source','dest','--preset','poor','--snr',str(level),'--seed',str(seed)],cwd=work,check=True,capture_output=True)
        pcm=(work/'dest').read_bytes();assert len(pcm)==len(data)-44
        inp.write_bytes(data[:44]+pcm)
    return work,digest(data),digest(inp.read_bytes())
def decode(o,work,payload,chunk,trace):
    ex='trace' if trace else 'rx';prefix=str(work/ex)
    p=subprocess.run([str(o/ex),'--chunk',str(chunk),'--expect',str(work/'payload'),'--dump',prefix,str(work/'test.wav')],capture_output=True,text=True,timeout=120)
    if p.returncode not in (0,1):raise RuntimeError(p.stderr)
    (work/(ex+'.log')).write_text(p.stdout+p.stderr)
    line,=[l for l in p.stdout.splitlines() if l.startswith('file=')]
    fields=dict(x.split('=',1) for x in ('whole_ok='+line.split(' whole_ok=')[1]).split())
    for k in ('cpu_whole','cpu_stream'):fields.pop(k)
    out=[]
    for kind in ('whole','stream'):
        d=Path(prefix+'.'+kind+'.bin').read_bytes()
        overlap=min(len(d),len(payload));err=sum((a^b).bit_count() for a,b in zip(d,payload))
        out.append(dict(sha=digest(d),length=len(d),overlap_bits=overlap*8,wrong_overlap_bits=err,missing_bits=8*max(0,len(payload)-len(d)),extra_bits=8*max(0,len(d)-len(payload))))
    info=dict(rc=p.returncode,fields=fields,blocks=[l for l in p.stdout.splitlines() if l.startswith('  block ')],outputs=out)
    if trace:
        path=None;seen=None;cuts=[];gates=[];native=[]
        for ln in p.stderr.splitlines():
            if ln.startswith('L629PATH'):path=ln.split()[1]
            elif ln.startswith('L629CUT '):
                assert seen is None
                raw=bytes.fromhex(ln.split(' bytes=')[1]);seen=(path,raw)
            elif ln.startswith('L629MARK '):
                assert seen and seen[0]==path
                raw=seen[1];b=bits(raw);i=int(ln.split()[1]);assert scan(b)==i
                ref=bits(payload)+MARK;overlap=min(len(ref),len(b))
                cuts.append(dict(path=path,bytes=len(raw),marker=i,truth_marker_distance=sum(x!=y for x,y in zip(b[1600:1632],MARK)) if len(b)>=1632 else None,
                    payload_errors=sum(x!=y for x,y in zip(b[:1600],ref[:1600])),payload_bits_observed=min(1600,len(b)),prefix_hash=digest(raw)))
                seen=None
            elif ln.startswith(('L629GATE ','L629SPAN ')):gates.append(path+' '+ln)
            elif ln.startswith(('L629RESULT ','L629FEED ','L629SCAN ')):native.append(path+' '+ln)
        assert seen is None
        info.update(cuts=cuts,gates=gates,native=native)
    return info
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    o=a.out.resolve();o.mkdir(parents=True,exist_ok=False);s=a.source.resolve();assert sys.byteorder=='little'
    build(s,o)
    target=(b'DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 '*4)[:200]
    cases=[]
    for j,mode in enumerate(('1200S','2400S'),1):
        cases.append((mode,target,mode+'-target',173,8))
        seed=6290100+j;rng=random.Random(seed)
        p=bytes(rng.randrange(256) for _ in range(200));assert scan(bits(p)+MARK)==1600
        for level in (None,8,4):cases.append((mode,p,mode+'-fresh-'+str(level),seed,level))
    assert scan(bits(target)+MARK)==1600
    with (o/'records.jsonl').open('x') as out:
        for mode,payload,tag,seed,lev in cases:
            work,clean,render=generate(o,mode,payload,tag,seed,lev)
            chunk=480 if lev is None else 479
            plain=decode(o,work,payload,chunk,False);tr=decode(o,work,payload,chunk,True)
            assert all(tr[k]==plain[k] for k in plain),(tag,plain,tr)
            tr.update(tag=tag,mode=mode,seed=seed,snr=lev,chunk=chunk,trace_identity=True,clean_sha256=clean,render_sha256=render)
            out.write(json.dumps(tr)+'\n');out.flush()
            print(tag,tr['fields'],tr['outputs'],flush=True)
            print('CUTS',tr['cuts'],flush=True)
            print('GATES',tr['gates'],flush=True)
if __name__=='__main__':main()
