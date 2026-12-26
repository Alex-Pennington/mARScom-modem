# SPDX-License-Identifier: GPL-3.0-or-later
"""607: bounded disjoint WID0 native overwrite-benefit control search.
No policy perturbation or candidate re-ranking. Fixed synthetic paired channels.
Score truth after receive only; original and winner identities are not published.
"""
import argparse, json, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
import numpy as np
import recovery603 as rec
import timing599 as t

# Freeze before receiving anything. Each seed shares payload, additive noise,
# direct waveform and echo across physical arms. No use of previous seeds.
PANEL=((6070101,-8,10,.85),(6070102,-10,10,.85),
       (6070103,-12,10,.55),(6070104,-12,10,.55),
       (6070105,-10,14,.80),(6070106,-12,14,.80))
ARMS=('base','fade','drift+','drift-','phase+','null')

def render(x,echo,begin,arm):
    if arm=='null':return np.zeros_like(x)
    if arm=='fade':
        ii=np.arange(len(x))
        a=np.clip((ii-(begin+2*128))/(4*128),0,1)
        e=np.clip((ii-(begin+40*128))/(8*128),0,1)
        env=.5*(1-np.cos(np.pi*a))*.5*(1+np.cos(np.pi*e))
        # Physical local fade of direct path, echo unchanged; no RX fault.
        y=x*(1-.65*env)+echo
        assert np.array_equal(y[:begin+2*128],(x+echo)[:begin+2*128])
        return y
    return t.render(x+echo,begin,arm)

def analyze(probe,f,bits):
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    env.update(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1')
    a=subprocess.run([probe,f],env=env,check=True,capture_output=True,text=True)
    env['SINDRI_REC603']='1'
    b=subprocess.run([probe,f],env=env,check=True,capture_output=True,text=True)
    assert a.stdout==b.stdout
    assert a.stderr.splitlines()==[l for l in b.stderr.splitlines() if not l.startswith(('Q603 ','V603 ','Z603 '))]
    st,sy,words,hs=t.prev.parse(b.stderr);got=t.b.parse_result(b.stdout)
    calls=[];detail=defaultdict(list);sig={}
    for l in b.stderr.splitlines():
        z=l.split()
        if not z:continue
        if z[0]=='Q603':
            bi,pos=map(int,z[1:3]);sig[pos]=(bi,float(z[3]),int(z[4]),float(z[5]),int(z[6]))
        elif z[0]=='Z603':
            detail[int(z[1]),z[2]].append(dict(alignment=int(z[3]),full=float(z[4]),train=float(z[5]),
                held=float(z[6]),valid=int(z[7]),windows=int(z[8])))
        elif z[0]=='V603':
            pos=int(z[1]);bi,bq,alt,tau,delay=sig[pos];assert tau==float(z[2]) and delay==int(z[3])
            orig,win=z[4:6];scores=[]
            for word in (orig,win):
                zz=detail[pos,word][:3];assert len(zz)==3 and all(x['valid']==x['windows'] for x in zz)
                j=max(range(3),key=lambda i:zz[i]['train'])
                scores.append(dict(full=max(x['full'] for x in zz),train=zz[j]['train'],
                    held=zz[j]['held'],alignment=zz[j]['alignment']))
            assert abs(scores[0]['full']-float(z[6]))<1e-11 and abs(scores[1]['full']-float(z[7]))<1e-11
            er=t.prev.errors(words,bits,bi) if bi<6 else None
            calls.append(dict(block=bi,bq=bq,alt=alt,timing=tau,delay=delay,changed=orig!=win,
                              rank=int(z[8]),ranked=int(z[9]),errors=er,scores=scores))
    er=[t.prev.errors(words,bits,j) for j in range(6)]
    return dict(trace_identity=True,acquired=bool(got[0]),eom=bool(got[2]),bits=got[3],
                exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                errors=er,calls=calls),st.get((1,'B')),hs.get(1)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    rec.build(a.root.resolve(),out,None)
    with (out/'summary.jsonl').open('x') as fh:
        for seed,snr,delay,amp in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=out) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
                subprocess.run([out/'probe','tx',d/'bits',d/'clean'],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/'clean',dtype=np.float64)
                e=amp*np.r_[np.zeros(delay),x[:-delay]]
                noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
                begin=len(x)-1920-6*5120;entry=None
                for arm in ARMS:
                    y=render(x,e,begin,arm)+noise
                    f=d/'audio';y.tofile(f)
                    row,state,h=analyze(out/'probe',f,bits)
                    row.update(seed=seed,snr=snr,physical_delay=delay,echo=amp,arm=arm)
                    if arm=='base':entry=(state,h)
                    elif arm!='null':
                        row['same_prior_state']=state is not None and entry[0]==state
                        row['target_changed']=h is not None and entry[1]!=h
                    row=json.loads(json.dumps(row,default=lambda x:x.item()))
                    fh.write(json.dumps(row)+'\n');fh.flush()
                    print(seed,arm,'exact',row['exact'],'eom',row['eom'],
                          'calls',[(c['block'],c['changed'],c['errors']) for c in row['calls']],flush=True)
if __name__=='__main__':main()
