# SPDX-License-Identifier: GPL-3.0-or-later
"""614: two prospective disjoint WID0 relative secondary lag seed groups.
Direct path remains fixed. Cubic fractional delay vs carrier phase control;
stock observation only, no candidate/policy changes.
"""
import argparse,json,os,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.signal import hilbert
from benefit607 import analyze
import recovery603 as rec
from slow612 import envelope

PANEL=((6140101,-12,10.25,.72,1.75),(6140102,-13,14.25,.72,-1.75))
ARMS=('base','clean','lag','phase','null')
def delay(x,lag):
    t=np.arange(len(x))-lag
    j=np.floor(t).astype(int);a=t-j
    # Four-point Lagrange, zero extension. Same interpolator for fixed and moving path.
    def s(k):
        u=j+k;return np.where((u>=0)&(u<len(x)),x[np.clip(u,0,len(x)-1)],0)
    return (-a*(a-1)*(a-2)/6)*s(-1)+((a+1)*(a-1)*(a-2)/2)*s(0)-((a+1)*a*(a-2)/2)*s(1)+((a+1)*a*(a-1)/6)*s(2)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prepared',type=Path);a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.prepared:probe=a.prepared.resolve()/'probe'
    else:rec.build(a.root.resolve(),o,None);probe=o/'probe'
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    with (o/'summary.jsonl').open('x') as fh:
        for seed,snr,lag,amp,span in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                subprocess.run([probe,'tx',d/'bits',d/'tx'],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/'tx',dtype=np.float64)
                assert np.array_equal(delay(x,0),x)
                fixed=amp*delay(x,lag)
                n=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
                start=len(x)-1920-6*5120
                w=envelope(len(x),start);delta=span*w
                # Same central phase rotation as physical delay at 1800 Hz;
                # no group-delay change in matched phase-only twin.
                variable=amp*delay(x,lag+delta)
                phase=np.where(w>0,(hilbert(fixed)*np.exp(-2j*np.pi*1800*delta/9600)).real,fixed)
                arms=dict(base=x+fixed+n,clean=x+fixed+n*10**(-6/20),
                          lag=x+variable+n,phase=x+phase+n,null=n.copy())
                for k in ('lag','phase'):
                    assert np.array_equal(arms[k][:start+2*128],arms['base'][:start+2*128])
                    assert not np.array_equal(arms[k],arms['base'])
                entry=None
                for arm in ARMS:
                    arms[arm].tofile(d/'wave')
                    row,state,h=analyze(probe,d/'wave',bits)
                    row.update(seed=seed,snr=snr,base_lag=lag,lag_span=span,echo=amp,arm=arm)
                    if arm=='base':entry=(state,h)
                    elif arm in ('lag','phase'):
                        row.update(same_prior_state=state is not None and state==entry[0],
                                   target_changed=h is not None and h!=entry[1])
                    fh.write(json.dumps(row,default=lambda x:x.item())+'\n');fh.flush()
                    print(seed,arm,'exact',row['exact'],'eom',row['eom'],'calls',
                          [(c['block'],c['changed'],c['errors']) for c in row['calls']],flush=True)
if __name__=='__main__':main()
