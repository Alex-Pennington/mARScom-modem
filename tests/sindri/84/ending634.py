#!/usr/bin/env python3
"""I06: distinguish native explicitly no-marker ending from cut standard burst."""
import argparse,json,random,struct,subprocess,sys
from pathlib import Path
import numpy as np
import adverse629 as a
import ending633 as e

PANEL=(6340101,6340102)
S=20*(1440+3*1440)
TAIL=48000
EXPECTED={'legacy-zero':3,'legacy-ordinary':3,'short-marker':4,'long-marker':5}

def makewav(audio):
    assert np.all(np.isfinite(audio)) and np.max(np.abs(audio),initial=0)<=1
    data=np.rint(audio*32767).astype('<i2').tobytes()
    return struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',len(data)+36,b'WAVE',b'fmt ',16,1,1,48000,96000,2,16,b'data',len(data))+data

def judge(o,d,data):
    native=a.decode(o,d,data,479,False);traced=a.decode(o,d,data,479,True)
    assert all(traced[k]==native[k] for k in native)
    obs=[];v=[];side=None;fallback=0
    for line in (d/'trace.log').read_text().splitlines():
        if line.startswith('L629PATH'):side=line.split()[1]
        elif line.startswith('L633PRE'):obs.append(dict(side=side,**{k:int(v) for k,v in (z.split('=') for z in line.split()[1:])}))
        elif line.startswith('L629RESULT'):v.append(dict(z.split('=') for z in line.split()[1:]))
        elif line.startswith('L633OFFLINE_FALLBACK'):fallback+=1
    assert len(v)==2
    traced.update(judge=obs,verdicts=v,offline_fallback=fallback,trace_identity=True)
    return traced

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    x=ap.parse_args();root=x.root.resolve();o=x.out.resolve();src=root/'third_party/m110-modem'
    assert sys.byteorder=='little' and subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD:third_party/m110-modem'],text=True).strip()==e.PIN
    o.mkdir(parents=True,exist_ok=False);e.build(src,o)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src'),str(src/'api/modem_tx.cpp'),str(Path(__file__).with_suffix('.cpp')), '-o',str(o/'legacy-tx')],check=True)
    with (o/'records.jsonl').open('x') as log:
        for seed in PANEL:
            r=random.Random(seed)
            normal=bytes(r.randrange(1,256) for _ in range(180))
            legacy=normal[:45]+bytes(89)
            long=legacy+bytes(1)+normal[135:]
            inputs={'legacy-zero':legacy,'legacy-ordinary':normal[:134],'short-marker':legacy,'long-marker':long}
            waves={}
            for tag,p in inputs.items():
                assert a.scan(a.bits(p)+a.MARK)==len(p)*8
                d=o/(str(seed)+'-'+tag+'-source');d.mkdir();(d/'payload').write_bytes(p)
                subprocess.run([str(o/'legacy-tx'),str(int(tag.endswith('marker'))),str(d/'payload'),str(d/'audio.f32')],check=True)
                raw=np.fromfile(d/'audio.f32',dtype='<f4')
                assert len(raw)==20*(1440+EXPECTED[tag]*1440+12),(tag,len(raw))
                waves[tag]=raw
            L=waves['legacy-zero'][:S];R=waves['long-marker'][:S]
            equal=L.tobytes()==R.tobytes()
            print(seed,'raw-prefix',len(L),equal,'float differences',np.count_nonzero(L.view('<u4')!=R.view('<u4')),flush=True)
            cases=[(k,w,inputs[k]) for k,w in waves.items()]
            cases += [('legacy-cut',L,legacy),('long-cut',R,long)]
            rng=np.random.default_rng(seed^0x634A1)
            cases += [('null',rng.normal(0,700/32767,len(waves['long-marker'])).astype('<f4'),b'')]
            group={}
            for tag,raw,data in cases:
                audio=np.concatenate((np.zeros(e.LEAD,np.float32),raw,np.zeros(TAIL,np.float32)))
                d=o/(str(seed)+'-'+tag);d.mkdir();(d/'payload').write_bytes(data);(d/'test.wav').write_bytes(makewav(audio))
                # Equal observed inputs may be replayed for two truth labels; count only one unique observation.
                sha=a.digest((d/'test.wav').read_bytes())
                # Native expect file affects reporting, not decoding. For the shared input, replay independently,
                # requiring full returned-byte hashes and native verdicts equal; count as one observation.
                tr=judge(o,d,data)
                tr.update(seed=seed,arm=tag,payload_sha=a.digest(data),render_sha=sha,raw_sha=a.digest(raw.tobytes()),raw_prefix_equal=equal,input_samples=len(audio))
                if tag=='long-cut' and sha==group['legacy-cut']['render_sha']:
                    prev=group['legacy-cut']
                    assert tr['verdicts']==prev['verdicts'] and all(p['sha']==q['sha'] for p,q in zip(tr['outputs'],prev['outputs']))
                group[tag]=tr;log.write(json.dumps(tr)+'\n');log.flush()
                print(seed,tag,[(v['success'],v['seq'],v['detected']) for v in tr['verdicts']],[(v['length'],v['wrong_overlap_bits'],v['missing_bits'],v['extra_bits']) for v in tr['outputs']],tr['judge'],flush=True)
if __name__=='__main__':main()
