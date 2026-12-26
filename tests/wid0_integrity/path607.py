# SPDX-License-Identifier: GPL-3.0-or-later
"""607 second bounded control panel, independent seeds and a secondary-path
phase transient; no rank, score or admission changes."""
import argparse, json, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.signal import hilbert
from benefit607 import analyze

PANEL=((6070201,-12,10,.70),(6070202,-13,10,.70),
       (6070203,-12,14,.80),(6070204,-13,14,.80))
ARMS=('base','echo+','echo-','echo-null','null')

def render(x,e,start,arm):
    if arm=='base':return x+e
    if arm=='null':return np.zeros_like(x)
    ii=np.arange(len(x));a=np.clip((ii-start-2*128)/(8*128),0,1)
    b=np.clip((ii-start-32*128)/(8*128),0,1)
    env=.5*(1-np.cos(np.pi*a))*.5*(1+np.cos(np.pi*b))
    k=np.flatnonzero(env)
    z=e.copy()
    if arm=='echo-null':z[k]*=1-.8*env[k]
    else:
        angle=np.pi*.75*(1 if arm=='echo+' else -1)*env[k]
        z[k]=(hilbert(e)[k]*np.exp(1j*angle)).real
    y=x+z
    assert np.array_equal(y[:start+2*128],(x+e)[:start+2*128])
    return y

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prepared',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    probe=a.prepared.resolve()/'probe'
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    with (out/'summary.jsonl').open('x') as fh:
        for seed,snr,delay,amp in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=out) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                subprocess.run([probe,'tx',d/'bits',d/'clean'],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/'clean',dtype=np.float64)
                e=amp*np.r_[np.zeros(delay),x[:-delay]]
                noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
                start=len(x)-1920-6*5120;entry=None
                for arm in ARMS:
                    (render(x,e,start,arm)+noise).tofile(d/'wave')
                    row,state,h=analyze(probe,d/'wave',bits)
                    row.update(seed=seed,snr=snr,physical_delay=delay,echo=amp,arm=arm)
                    if arm=='base':entry=state,h
                    elif arm!='null':
                        row['same_prior_state']=state is not None and state==entry[0]
                        row['target_changed']=h is not None and h!=entry[1]
                    row=json.loads(json.dumps(row,default=lambda x:x.item()))
                    fh.write(json.dumps(row)+'\n');fh.flush()
                    print(seed,arm,'exact',row['exact'],'eom',row['eom'],
                          'calls',[(c['block'],c['changed'],c['errors']) for c in row['calls']],flush=True)
if __name__ == '__main__':main()
