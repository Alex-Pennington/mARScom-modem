#!/usr/bin/env python3
"""I06: actual early block emission versus heuristic terminal trimming boundaries."""
import argparse,json,random,subprocess,sys
from pathlib import Path
import numpy as np
import adverse629 as a
import ending633 as e
import ending634 as g

PANEL=(6350101,6350102)
ARMS=(('legacy38',38,False),('legacy39',39,False),('legacy43',43,False),('legacy44',44,False),('modern44',44,True))
CHUNKS=(479,4096)

def build(s,o):
    e.build(s,o)
    p=o/'rxtrace.cpp';x=p.read_text()
    x=a.patch(x,'''            S.ready.push_back(stream_record(e, bytes, false, q_span, from_dfe));
            S.emitted++;''','''            std::fprintf(stderr,"L635EMIT index=%zu through=%zu bits=%zu last_sig=%ld eof=%d\\n",e,through,S.bits.size(),S.last_sig,int(S.eof));
            S.ready.push_back(stream_record(e, bytes, false, q_span, from_dfe));
            S.emitted++;''')
    x=a.patch(x,'''        const size_t nb = std::min((msg_frames + S.bf - 1) / S.bf, record_blocks(result.data.size()));
        const bool quality_fail''','''        const size_t nb = std::min((msg_frames + S.bf - 1) / S.bf, record_blocks(result.data.size()));
        std::fprintf(stderr,"L635FINAL emitted=%zu nb=%zu bytes=%zu marker=%ld seq=%d detected=%d success=%d ready=%zu\\n",
            S.emitted,nb,result.data.size(),eom_bit,int(result.eom_sequence),int(result.eom_detected),int(result.success),S.ready.size());
        const bool quality_fail''')
    p.write_text(x)
    h=o/'htrace.cpp';y=h.read_text()
    y=a.patch(y,'''    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;''','''    std::fprintf(stderr,"L635CAT bytes=%zu hex=",cat.size());
    for(auto q:cat)std::fprintf(stderr,"%02x",q);
    std::fprintf(stderr,"\\n");
    const bool same = w.data == s.data && w.success == s.success && w.eom_detected == s.eom_detected;''')
    h.write_text(y)
    flags=['g++','-std=c++17','-O2','-pthread','-I'+str(s),'-I'+str(s/'src')]
    subprocess.run(flags+[str(p),str(h),'-o',str(o/'trace')],check=True)
    subprocess.run(flags+[str(s/'api/modem_tx.cpp'),str(Path(__file__).with_name('ending634.cpp')),'-o',str(o/'legacy-tx')],check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    x=ap.parse_args();root=x.root.resolve();o=x.out.resolve();s=root/'third_party/m110-modem'
    assert sys.byteorder=='little' and subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD:third_party/m110-modem'],text=True).strip()==e.PIN
    o.mkdir(parents=True,exist_ok=False);build(s,o)
    with (o/'records.jsonl').open('x') as log:
        for seed in PANEL:
            r=random.Random(seed);normal=bytes(r.randrange(1,256) for _ in range(134))
            for name,n,marker in ARMS:
                payload=normal[:-n]+bytes(n);assert a.scan(a.bits(payload)+a.MARK)==1072
                w=o/(str(seed)+'-'+name);w.mkdir();(w/'payload').write_bytes(payload)
                subprocess.run([str(o/'legacy-tx'),str(int(marker)),str(w/'payload'),str(w/'audio.f32')],check=True)
                raw=np.fromfile(w/'audio.f32',dtype='<f4')
                assert len(raw)==20*(1440+(4 if marker else 3)*1440+12)
                wav=g.makewav(np.concatenate((np.zeros(e.LEAD,np.float32),raw,np.zeros(g.TAIL,np.float32))))
                for chunk in CHUNKS:
                    d=w/str(chunk);d.mkdir();(d/'payload').write_bytes(payload);(d/'test.wav').write_bytes(wav)
                    native=a.decode(o,d,payload,chunk,False);tr=a.decode(o,d,payload,chunk,True)
                    assert all(tr[k]==native[k] for k in native)
                    j=[];q=[];final=[];cat=[];verdict=[];fallback=0
                    for line in (d/'trace.log').read_text().splitlines():
                        if line.startswith(('L633PRE ','L635EMIT ','L635FINAL ')):
                            rec={k:int(v) for k,v in (z.split('=') for z in line.split()[1:])}
                            (j if line.startswith('L633PRE ') else q if line.startswith('L635EMIT ') else final).append(rec)
                        elif line.startswith('L635CAT '):
                            v=bytes.fromhex(line.split(' hex=')[1]);assert int(line.split()[1].split('=')[1])==len(v);cat.append(v)
                        elif line.startswith('L629RESULT '):verdict.append(dict(z.split('=') for z in line.split()[1:]))
                        elif line.startswith('L633OFFLINE_FALLBACK'):fallback+=1
                    assert len(cat)==1 and len(verdict)==2
                    cat=cat[0];out=(d/'trace.stream.bin').read_bytes()
                    assert int(tr['fields']['blocks_same'])==int(cat==out)
                    assert len(cat)==int(tr['fields']['blocks_bytes'])
                    row=dict(seed=seed,arm=name,chunk=chunk,user_zeros=n,marker_intended=marker,wav_sha=a.digest(wav),payload_sha=a.digest(payload),
                             judge=j,early=q,final=final,verdict=verdict,cat=dict(length=len(cat),sha=a.digest(cat),wrong_overlap_bits=sum((b^c).bit_count() for b,c in zip(cat,payload)),
                             missing_bits=8*max(0,len(payload)-len(cat)),extra_bits=8*max(0,len(cat)-len(payload))),fallback=fallback,trace_identity=True,**tr)
                    log.write(json.dumps(row)+'\n');log.flush()
                    print(seed,name,chunk,'final',[(t['length'],t['wrong_overlap_bits'],t['missing_bits'],t['extra_bits']) for t in tr['outputs']],
                          'cat',len(cat),'same',cat==out,'last/eom',[(b.split(' last=')[1]) for b in tr['blocks']],final,flush=True)
if __name__=='__main__':main()
