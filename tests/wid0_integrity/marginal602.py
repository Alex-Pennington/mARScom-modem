# SPDX-License-Identifier: GPL-3.0-or-later
"""602: Decision-marginalized WID 0 timing, read-only observation.
Fresh synthetic paired physical envelope displacement, phase-only, and null.
Run in a new directory (no private fixtures). Never feed truth to decoder.
"""
import argparse, json, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
import numpy as np
import timing599 as t

SEEDS=((6020101,-6),(6020102,-12),(6020103,-6),(6020104,-12))
ARMS=t.ARMS
METHODS=('native','pre','known','marginal')
# Frozen primary: settled envelope +/-0.9 chip, both step and ramp,
# symbols 28..39. A candidate must lower per-seed aggregate absolute
# error, not lower aggregate sign accuracy, and not worsen per-seed
# phase-only displacement error. Also report pre-onset and ramp.
# This is a diagnostic, not a delivery selector or acceptance test.
WINDOWS={'pre':range(2),'ramp':range(4,26),'plateau':range(28,40)}

def physical(arm,i):
    if not arm.startswith(('step','drift')):return 0.
    rise=24 if arm.startswith('drift') else 1
    a=np.clip((i+.5-2)/rise,0,1)
    return (3.6 if arm.endswith('+') else -3.6)*.5*(1-np.cos(np.pi*a))

def measure(probe,f,known,arm):
    env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    a=subprocess.run([probe,f],env=env,check=True,capture_output=True,text=True)
    env.update(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1',SINDRI_TIMING599='1')
    q=subprocess.run([probe,f],env=env,check=True,capture_output=True,text=True)
    assert a.stdout==q.stdout
    st,sy,words,hs=t.prev.parse(q.stderr);got=t.b.parse_result(q.stdout)
    tr={}
    for l in q.stderr.splitlines():
        z=l.split()
        if not z or z[0]!='T599':continue
        bi,i,dn,dh=map(int,z[1:5])
        if bi!=1 or arm=='null':continue
        tau,w0,w1,dl,native=map(float,z[5:10])
        v=np.array(list(map(float,z[10:]))).reshape(4,6)
        pre=t.triplet(*v[dn,:3])
        mixed=t.triplet(v[dn,3],v[dn,1],v[dn,5])
        assert abs(mixed[0]*dl-native)<1e-10
        ref=int(known[bi][i]);kt=t.triplet(*v[ref,:3])
        # Sum coherent power over the entire dibit alphabet at SAME w,tau.
        mt=t.triplet(*np.sum(v[:,:3]**2,axis=0))
        tr[i]={'est':dict(native=tau+native,pre=tau+pre[0]*dl,
                          known=tau+kt[0]*dl,marginal=tau+mt[0]*dl),
               'curv':dict(native=mixed[1],pre=pre[1],known=kt[1],marginal=mt[1]),
               'native_correct':dn==ref,'tau':tau,'dl':dl}
    if tr:assert set(tr)==set(range(40))
    return got,st,words,hs,tr

def run(probe,out):
    p=out/'summary.jsonl'
    if p.exists():raise FileExistsError(p)
    for seed,snr in SEEDS:
        rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
        with TemporaryDirectory(dir=out) as td:
            d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
            env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
            env['SINDRI_TX599']='1'
            q=subprocess.run([probe,'tx',d/'bits',d/'clean'],env=env,check=True,capture_output=True,text=True)
            known={int(v[1]):v[2] for l in q.stderr.splitlines() if (v:=l.split()) and v[0]=='TX599'}
            assert len(known)==7 and all(len(s)==40 for s in known.values())
            x=np.fromfile(d/'clean',dtype=np.float64)
            noise=rng.normal(0,np.sqrt(np.mean(x[1920:-1920]**2)*10**(-snr/10)),len(x))
            base=x+.55*np.r_[np.zeros(10),x[:-10]]
            start=len(x)-1920-6*5120
            base_tr={};entry=None
            for arm in ARMS:
                y=t.render(base,start,arm)+noise
                f=d/'audio';y.tofile(f)
                got,st,words,hs,tr=measure(probe,f,known,arm)
                er=[t.prev.errors(words,bits,i) for i in range(3)]
                row=dict(seed=seed,snr=snr,arm=arm,trace_identity=True,acquired=bool(got[0]),
                         eom=bool(got[2]),bits=got[3],
                         exact=got[:4]==[1,1,1,len(bits)] and got[-1]==np.packbits(bits).tobytes().hex(),
                         errors=er,trace_symbols=len(tr))
                if arm=='base':base_tr=tr;entry=(st.get((1,'B')),er[0],hs.get(1))
                elif arm!='null':
                    row['prior_state_equal']=st.get((1,'B'))==entry[0] and er[0]==entry[1] and entry[0] is not None
                    row['changed_target_input']=hs.get(1)!=entry[2] and hs.get(1) is not None
                if tr and base_tr and arm!='base':
                    for name,ii in WINDOWS.items():
                        idx=list(ii);truth=np.array([physical(arm,i) for i in idx])
                        row[name]={}
                        for m in METHODS:
                            v=np.array([tr[i]['est'][m]-base_tr[i]['est'][m] for i in idx])
                            row[name][m]=dict(n=len(v),mae=float(np.mean(abs(v-truth))),bias=float(np.mean(v-truth)),
                                 sign=int(np.sum((np.sign(v)==np.sign(truth))&(truth!=0))),
                                 nonzero=int(np.sum(truth!=0)),mean=float(np.mean(v)),
                                 nonconcave=sum(tr[i]['curv'][m]<=0 for i in idx),
                                 mean_abs=float(np.mean(abs(v))))
                    row['tau_end']=tr[39]['tau']-base_tr[39]['tau']
                row=json.loads(json.dumps(row,default=lambda x:x.item()))
                with p.open('a') as fh:fh.write(json.dumps(row)+'\n')
                print(seed,snr,arm,row['exact'],row['eom'],row['trace_symbols'],flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--probe',type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.probe:probe=a.probe.resolve()
    else:
        if not a.root:ap.error('--root required when building')
        t.build(a.root.resolve(),o,a.prepared.resolve() if a.prepared else None)
        probe=o/'probe'
    run(probe,o)

if __name__=='__main__':main()
