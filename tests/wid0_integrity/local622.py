# SPDX-License-Identifier: GPL-3.0-or-later
"""622: prospectively frozen localized in-channel additive interference and off-time twin.
No receiver or ranking change. A fixed real pulse is added at one physical word,
or shifted by exactly two words on identical wanted and broadband-noise audio.
"""
import argparse, hashlib, json, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.signal import firwin, windows
from benefit607 import analyze
from relative614 import delay
import recovery603 as rec

# seed, broadband sample-domain SNR dB, fixed secondary lag in samples,
# amplitude ratio, added pulse RMS power vs direct reference in dB.
PANEL=((6220101,-10,10.25,.85,2),(6220102,-12,14.25,.80,5),
       (6220103,-13,12.75,.75,8),(6220104,-12,10.5,.65,5))
ARMS=("base","clean","target","offtime","null","null-target")
SPS=128
WORD=40*SPS
PULSE_LEN=32*SPS

def digest(x):
    return hashlib.sha256(np.asarray(x,dtype="<f8").tobytes()).hexdigest()

def interference(seed,direct_power,db):
    # In-band real filtered Gaussian pulse. Independent draw stream from wanted/noise.
    rng=np.random.default_rng(seed ^ 0x622B1)
    filt=firwin(129,[750,2250],pass_zero=False,fs=9600)
    raw=np.convolve(rng.normal(size=PULSE_LEN+128),filt,mode="valid")
    z=raw*windows.tukey(PULSE_LEN,alpha=.25)
    return z*np.sqrt(direct_power*10**(db/10)/np.mean(z*z))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",required=True,type=Path);ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=False)
    rec.build(a.root.resolve(),o,None);probe=o/"probe"
    env={k:v for k,v in os.environ.items() if not k.startswith("SINDRI_")}
    with (o/"summary.jsonl").open("x") as fh:
        for seed,snr,lag,amp,db in PANEL:
            rng=np.random.default_rng(seed);bits=rng.integers(0,2,240,dtype=np.uint8)
            with TemporaryDirectory(dir=o) as td:
                d=Path(td);(d/"bits").write_text("".join(map(str,bits)))
                subprocess.run([probe,"tx",d/"bits",d/"tx"],env=env,check=True,capture_output=True,text=True)
                x=np.fromfile(d/"tx",dtype=np.float64)
                assert np.array_equal(delay(x,0),x)
                e=amp*delay(x,lag)
                power=np.mean(x[1920:-1920]**2)
                n=rng.normal(0,np.sqrt(power*10**(-snr/10)),len(x))
                start=len(x)-1920-6*WORD  # native second payload word
                on=start+4*SPS
                off=on+2*WORD
                pulse=interference(seed,power,db)
                p=np.zeros_like(x);q=np.zeros_like(x)
                p[on:on+PULSE_LEN]=pulse
                q[off:off+PULSE_LEN]=pulse
                assert np.array_equal(p[on:on+PULSE_LEN],q[off:off+PULSE_LEN])
                assert abs(np.mean(pulse**2)/power-10**(db/10))<1e-12
                y=x+e+n
                arms=dict(base=y,clean=x+e+n*10**(-6/20),target=y+p,offtime=y+q,
                          null=n.copy(),**{"null-target":n+p})
                # No alteration to wanted, noise or prior coordinates.
                assert np.array_equal(arms["target"][:on],y[:on])
                assert np.array_equal(arms["offtime"][:off],y[:off])
                assert np.array_equal(arms["target"][on+PULSE_LEN:],y[on+PULSE_LEN:])
                assert np.array_equal(arms["offtime"][off+PULSE_LEN:],y[off+PULSE_LEN:])
                entry=None
                for arm in ARMS:
                    arms[arm].tofile(d/"wave")
                    row,state,h=analyze(probe,d/"wave",bits)
                    row.update(seed=seed,snr=snr,lag=lag,echo=amp,interference_db=db,arm=arm,
                               pulse_start=on if arm in ("target","null-target") else off if arm=="offtime" else None,
                               pulse_energy=float(np.dot(pulse,pulse)),
                               pulse_sha=digest(pulse),wave_sha=digest(arms[arm]),
                               direct_sha=digest(x),noise_sha=digest(n))
                    if arm=="base":entry=(state,h)
                    elif arm in ("target","offtime"):
                        row.update(same_prior_state=state is not None and state==entry[0],
                                   target_observed=h is not None and entry[1] is not None,
                                   target_changed=h is not None and entry[1] is not None and h!=entry[1])
                    fh.write(json.dumps(row,default=lambda z:z.item())+"\n");fh.flush()
                    print(seed,arm,"exact",row["exact"],"eom",row["eom"],"calls",
                          [(c["block"],c["changed"],c["errors"]) for c in row["calls"]],flush=True)
if __name__=="__main__":main()
