# SPDX-License-Identifier: GPL-3.0-or-later
"""612: bounded disjoint slow physical fade controls near native eligibility.
No candidate ranking, threshold or selection changes; no prior archive inputs.
"""
import argparse, json, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.signal import hilbert
from benefit607 import analyze
import recovery603 as rec

# Predeclare four independent clusters, same data/noise within each group.
# Longer raised-cosine fade than the 607 local pulse: 1.0 -> .18 over one
# word, hold .18 for one word, return to 1 over one word.
PANEL=((6120101,-10,10,.65),(6120102,-12,14,.80),
       (6120103,-13,10,.80),(6120104,-14,14,.65))
ARMS=('base','clean','fade','phase','null')

def envelope(n,start):
    z=np.arange(n,dtype=float)-(start+2*128)
    a=np.clip(z/(40*128),0,1)
    b=np.clip((z-80*128)/(40*128),0,1)
    return .5*(1-np.cos(np.pi*a))*.5*(1+np.cos(np.pi*b))

def render(x,e,noise,start,arm):
    if arm=='base':return x+e+noise
    if arm=='clean':return x+e+noise*10**(-6/20)
    if arm=='null':return noise.copy()
    w=envelope(len(x),start)
    if arm=='fade':a=x*(1-.82*w)
    else:a=np.where(w>0,(hilbert(x)*np.exp(1j*np.pi*.5*w)).real,x)
    y=a+e+noise
    assert np.array_equal(y[:start+2*128],(x+e+noise)[:start+2*128])
    return y

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--prepared',type=Path);z=a.parse_args();o=z.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if z.prepared:probe=z.prepared.resolve()/'probe'
    else:rec.build(z.root.resolve(),o,None);probe=o/'probe'
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    with (o/'summary.jsonl').open('x') as fh:
        for seed,snr,delay,amp in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                subprocess.run([probe,'tx',d/'bits',d/'tx'],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/'tx',dtype=np.float64)
                e=amp*np.r_[np.zeros(delay),x[:-delay]]
                n=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
                start=len(x)-1920-6*5120
                entry=None
                for arm in ARMS:
                    render(x,e,n,start,arm).tofile(d/'wave')
                    row,state,h=analyze(probe,d/'wave',bits)
                    row.update(seed=seed,snr=snr,physical_delay=delay,echo=amp,arm=arm)
                    if arm=='base':entry=(state,h)
                    elif arm in ('fade','phase'):
                        row.update(same_prior_state=state is not None and state==entry[0],
                                   target_changed=h is not None and h!=entry[1])
                    fh.write(json.dumps(row,default=lambda x:x.item())+'\n');fh.flush()
                    print(seed,arm,'exact',row['exact'],'eom',row['eom'], 'calls',
                        [(c['block'],c['changed'],c['errors']) for c in row['calls']],flush=True)
if __name__=='__main__':main()
