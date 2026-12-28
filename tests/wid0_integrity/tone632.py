# SPDX-License-Identifier: GPL-3.0-or-later
"""632: localized coherent two-tone interference; no RX change or ranking."""
import argparse,json,os,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.signal import windows
import local622 as p
import exit627 as ex

# seed, sample-domain SNR, echo delay (samples), relative amplitude,
# pulse/direct RMS power dB, frequencies Hz. Frozen before decoding.
PANEL=((6320101,-12,10.25,.70,5,(1350,2250)),
       (6320102,-13,14.25,.80,8,(1200,2100)))
ARMS=('base','clean','target','offtime','null','null-target')

def pulse(seed,power,db,frequencies):
    rng=np.random.default_rng(seed^0x632A1)
    phases=rng.uniform(0,2*np.pi,2)
    t=np.arange(p.PULSE_LEN)/9600.
    z=sum(np.cos(2*np.pi*f*t+ph) for f,ph in zip(frequencies,phases))
    z*=windows.tukey(p.PULSE_LEN,alpha=.25)
    z*=np.sqrt(power*10**(db/10)/np.mean(z*z))
    assert np.isclose(np.mean(z*z)/power,10**(db/10),rtol=1e-12,atol=0)
    return z,phases.tolist()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    a=ap.parse_args();root=a.root.resolve();o=a.out.resolve()
    native=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD:third_party/m110-modem/src/m110d'],text=True).strip()
    assert native=='6bac8a90f66ceb6035023f95cac16c25505a1010',native
    o.mkdir(parents=True,exist_ok=False);ex.build(root,o)
    probe=o/'probe';env={k:v for k,v in os.environ.items() if not k.startswith('SINDRI_')}
    trenv=env|dict(SINDRI_CARRY595='1',SINDRI_CARRY_FRESH595='1',SINDRI_REC603='1',SINDRI_EXIT627='1')
    with (o/'records.jsonl').open('x') as log:
        for seed,snr,lag,amp,db,freq in PANEL:
            rng=np.random.default_rng(seed)
            bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/'bits').write_text(''.join(map(str,bits)))
                subprocess.run([probe,'tx',d/'bits',d/'tx'],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/'tx',dtype=np.float64);assert np.array_equal(p.delay(x,0),x)
                echo=amp*p.delay(x,lag);power=np.mean(x[1920:-1920]**2)
                n=rng.normal(0,np.sqrt(power*10**(-snr/10)),len(x));y=x+echo+n
                on=len(x)-1920-6*p.WORD+4*p.SPS;off=on+2*p.WORD
                z,ph=pulse(seed,power,db,freq);u=np.zeros_like(x);v=np.zeros_like(x)
                u[on:on+p.PULSE_LEN]=z;v[off:off+p.PULSE_LEN]=z
                assert np.array_equal(u[on:on+p.PULSE_LEN],v[off:off+p.PULSE_LEN])
                arms=dict(base=y,clean=x+echo+n*10**(-6/20),target=y+u,offtime=y+v,
                          null=n.copy(),**{'null-target':n+u})
                for arm,begin in [('target',on),('offtime',off)]:
                    assert np.array_equal(arms[arm][:begin],y[:begin])
                    assert np.array_equal(arms[arm][begin+p.PULSE_LEN:],y[begin+p.PULSE_LEN:])
                entry=None
                for arm in ARMS:
                    f=d/'wave';arms[arm].tofile(f)
                    row,state,h=ex.evaluate(probe,f,bits)
                    pristine=subprocess.run([probe,f],env=env,check=True,capture_output=True,text=True)
                    traced=subprocess.run([probe,f],env=trenv,check=True,capture_output=True,text=True)
                    assert pristine.stdout==traced.stdout
                    row.update(seed=seed,arm=arm,snr=snr,lag=lag,echo=amp,interference_db=db,
                               tone_hz=freq,tone_phase=ph,pulse_start=on if arm in ('target','null-target') else off if arm=='offtime' else None,
                               pulse_sha=p.digest(z),pulse_energy=float(z@z),wave_sha=p.digest(arms[arm]),
                               direct_sha=p.digest(x),noise_sha=p.digest(n),pristine_identity=True)
                    if arm=='base':entry=state,h
                    elif arm in ('target','offtime'):
                        row.update(prior_observed=state is not None and entry[0] is not None,
                                   same_prior_state=state is not None and state==entry[0],
                                   target_observed=h is not None and entry[1] is not None,
                                   target_changed=h is not None and entry[1] is not None and h!=entry[1])
                    log.write(json.dumps(row,default=lambda a:a.item())+'\n');log.flush()
                    print(seed,arm,'exact',row['exact'],'eom',row['eom'],'calls',
                          [(c['block'],c['changed'],c['errors']) for c in row['calls']],flush=True)
if __name__=='__main__':main()
