#!/usr/bin/env python3
"""600S physical cut and native legacy zero-tail EOM attribution. No RX change."""
import argparse,json,random,struct,subprocess,sys
from pathlib import Path
import numpy as np
import adverse629 as a

PANEL=(6330101,6330102)
# 48 kHz, 2400 sym/s, short preamble three 480-symbol frames, 36
# 40-symbol frames per 0.6 s information block (45 bytes).
LEAD=24000
SPS=20
PRE=3*480
BLOCK=36*40
CUT=LEAD+SPS*(PRE+3*BLOCK+2*40) # two frames into fourth block, before EOM
ARMS=('zero-full','zero-cut','zero-silent','ordinary-full','ordinary-cut','ordinary-silent','short-full','null')
PIN='dcce5acb9f4058e875facc245b8282bd4a29d087'

def pcm(w):
    b=w.read_bytes()
    assert b[:4]==b'RIFF' and b[36:40]==b'data' and len(b)==44+struct.unpack_from('<I',b,40)[0]
    return b[44:]
def wav(pcmbytes,template):
    b=bytearray(template[:44]);struct.pack_into('<I',b,4,len(pcmbytes)+36);struct.pack_into('<I',b,40,len(pcmbytes))
    return bytes(b)+pcmbytes

def build(s,o):
    a.build(s,o)
    p=o/'rxtrace.cpp';x=p.read_text()
    x=a.patch(x,'''        const size_t pattern = static_cast<size_t>(mode_cfg.unknown_data_len + mode_cfg.known_data_len);
        result.eom_sequence = eom_bit >= 0;''','''        const size_t pattern = static_cast<size_t>(mode_cfg.unknown_data_len + mode_cfg.known_data_len);
        size_t z633=0;
        for(auto i=decoded.rbegin();i!=decoded.rend()&&*i==0;++i)++z633;
        std::fprintf(stderr,"L633PRE marker=%ld bytes=%zu zeros=%zu min_zeros=%d sig=%zu whole=%zu seen=%zu\\n",
             eom_bit,decoded.size(),z633,std::max(40,(4*mode_cfg.unknown_data_len*3/16)*3/2),sig,whole,blocks_seen);
        result.eom_sequence = eom_bit >= 0;''')
    x=a.patch(x,'''    void stream_fallback() {
        StreamState& S = *st_;
        stream_records(decode_locked(S.raw));''','''    void stream_fallback() {
        StreamState& S = *st_;
        std::fprintf(stderr,"L633OFFLINE_FALLBACK\\n");
        stream_records(decode_locked(S.raw));''')
    p.write_text(x)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(s),'-I'+str(s/'src'),
                    str(p),str(o/'htrace.cpp'),'-o',str(o/'trace')],check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    arg=ap.parse_args();root=arg.root.resolve();o=arg.out.resolve()
    assert sys.byteorder=='little'
    assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD:third_party/m110-modem'],text=True).strip()==PIN
    o.mkdir(parents=True,exist_ok=False);build(root/'third_party/m110-modem',o)
    with (o/'records.jsonl').open('x') as log:
        for seed in PANEL:
            r=random.Random(seed)
            normal=bytes(r.randrange(1,256) for _ in range(180))
            zero=normal[:45]+bytes(90)+normal[135:]
            payloads={'zero':zero,'ordinary':normal,'short':zero[:135]}
            waves={}
            for name,data in payloads.items():
                assert a.scan(a.bits(data)+a.MARK)==len(data)*8
                d=o/(str(seed)+'-'+name+'-source');d.mkdir();(d/'payload').write_bytes(data)
                subprocess.run([str(o/'tx'),'--mode','600S','--lead','0.5','--tail','1.0',str(d/'payload'),str(d/'clean.wav')],
                               check=True,capture_output=True,text=True)
                b=pcm(d/'clean.wav');w=(d/'clean.wav').read_bytes()
                blocks=(len(data)*8+32+144+359)//360
                n=len(b)//2
                assert n==LEAD+SPS*(PRE+BLOCK*blocks+12)+48000,(name,n,blocks)
                waves[name]=(b,w)
            assert len(waves['zero'][0])==len(waves['ordinary'][0])
            for arm in ARMS:
                name=arm.split('-')[0] if arm!='null' else 'zero'
                data=payloads[name];full,template=waves[name]
                if arm.endswith('-cut'):
                    audio=full[:2*CUT]
                elif arm.endswith('-silent'):
                    audio=full[:2*CUT]+bytes(len(full)-2*CUT)
                elif arm=='null':
                    rng=np.random.default_rng(seed^0x633A1)
                    audio=np.clip(np.rint(rng.normal(0,700,len(full)//2)),-32768,32767).astype('<i2').tobytes()
                else:
                    audio=full
                if arm.endswith(('-cut','-silent')):
                    assert len(full)>2*CUT and audio[:2*CUT]==full[:2*CUT]
                d=o/(str(seed)+'-'+arm);d.mkdir();(d/'payload').write_bytes(data)
                (d/'test.wav').write_bytes(wav(audio,template))
                plain=a.decode(o,d,data,479,False);tr=a.decode(o,d,data,479,True)
                assert all(tr[k]==plain[k] for k in plain)
                obs=[];results=[];offline_fallback=0;side=None
                for line in (d/'trace.log').read_text().splitlines():
                    if line.startswith('L629PATH'):side=line.split()[1]
                    elif line.startswith('L633PRE'):
                        obs.append(dict(side=side,**{k:int(v) for k,v in (z.split('=') for z in line.split()[1:])}))
                    elif line.startswith('L633OFFLINE_FALLBACK'):offline_fallback+=1
                    elif line.startswith('L629RESULT'):
                        results.append(dict(z.split('=') for z in line.split()[1:]))
                assert len(results)==2
                tr.update(seed=seed,arm=arm,payload_sha=a.digest(data),source_sha=a.digest(template),
                          render_sha=a.digest((d/'test.wav').read_bytes()),input_samples=len(audio)//2,
                          true_marker=len(data)*8,cut_sample=CUT if arm.endswith(('-cut','-silent')) else None,
                          judge=obs,verdicts=results,offline_fallback=offline_fallback,trace_identity=True)
                log.write(json.dumps(tr)+'\n');log.flush()
                print(seed,arm,[(v['success'],v['seq'],v['detected']) for v in results],
                      [(v['length'],v['wrong_overlap_bits'],v['missing_bits']) for v in tr['outputs']],obs,offline_fallback,flush=True)
if __name__=='__main__':main()
