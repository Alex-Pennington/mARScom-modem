# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate absolute sample phase from preamble and an agreed earlier word.
No reference bits or target-block residuals participate in phase selection.
"""
from copy import copy
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline
from clock537 import CASES, WORK, trace, root
from transfer536 import (BANDS, grid, passes, times, digits, estimate,
                         read, translate, union)
from rank535 import chips, pulse

PAIRS = {5310204:(9,10),5350502:(18,19),5360502:(-11,-10),
         5360503:(-11,-10),5351501:(9,10)}
STEPS = np.arange(-16,17)/8


class PhaseBoundary(ValueError):
    """The phase grid cannot distinguish an edge from a point outside."""


def source(resume):
    return (Path('mix535')/str(resume),'resume') if resume else (root,'stock')


def shifted(z,band,freq,delay,shift):
    phase = copy(z)
    phase.start += shift/2
    model = translate(phase,band,freq,delay)
    model.start = z.start
    assert model.y is z.y
    return model


def response(chip_sequence,band,freq):
    impulse,peak = pulse(band,freq)
    tx = np.zeros(4*len(chip_sequence),complex)
    tx[::4] = chip_sequence
    signal = np.convolve(tx,impulse)
    return CubicSpline(np.arange(len(signal))-peak,signal,extrapolate=False)


def estimate_two(f,coordinates,delay,signals,basis,masks):
    assert not np.any(masks[0]&masks[1])
    errors = []
    for shift in STEPS:
        x = f(coordinates[:,None]+shift-np.array([0.,delay]))
        a = (x[:,:,None]*basis[:,None,:]).reshape(len(x),-1)
        assert np.isfinite(a).all()
        residuals = []
        for keep in masks:
            coef,_,rank,_ = np.linalg.lstsq(a[keep],signals[keep],rcond=None)
            assert rank==a.shape[1]
            residuals.append(np.linalg.norm(signals[keep]-a[keep]@coef)**2)
        errors.append(residuals)
    return STEPS[np.argmin(errors,axis=0)]


def freeze(case):
    seed,anchor,indices,resume = case
    tau = trace(seed,resume)
    r = read(seed)
    b,_,d,_,_ = estimate(r)[-1]
    band = BANDS[b]
    k = np.arange(104,len(r.signal)-104)
    split = len(r.signal)//2
    pre = estimate_two(response(r.chips,band,r.frequency),k,d,r.signal[k],
                       np.ones((len(k),1)),(k<split-32,k>=split+32))
    folder,prefix = source(resume)
    old = passes(seed,anchor,folder,prefix)
    assert len(set(old))==1 and anchor<min(indices)
    z = grid(seed,anchor,folder,prefix)
    encoded = digits(((np.array([old[0]])[:,None]>>np.arange(40))&1))[0]
    waveform = chips()[np.arange(40),encoded].ravel()
    f = response(waveform,band,r.frequency)
    n = z.start+np.arange(z.y.shape[1])
    # Interleave eight groups of five Walsh intervals with both edges guarded.
    keep = (n%320>=z.guard)&(n%320<320-z.guard)&(n>=64)&(n<2496)
    masks = tuple(keep&((n//320)%2==j) for j in range(2))
    basis = np.polynomial.legendre.legvander(times(z),2)
    prior = estimate_two(f,2*n+tau[anchor],d,z.y[1,:,None],basis,masks)
    # Positive phase advances template time. Remove the anchor's timing
    # adjustment above, then apply the receiver's own adjustment at each target.
    # Snap each origin separately to the nearest eighth of an input sample.
    values = np.r_[pre,prior]
    if np.any(abs(values)>=2):
        raise PhaseBoundary(seed,values.tolist())
    shifts = {str(i):list(np.rint(8*(values+tau[i]))/8) for i in indices}
    print(seed,'anchor',anchor,'preamble/prior',values,'template shifts',shifts,flush=True)
    return dict(band=b,delay=d,origins=values.tolist(),shifts=shifts,
                sha=(root/str(seed)/'ready').read_text())


def targets(case):
    s,_,indices,resume = case
    phase = json.loads((WORK/'phase.json').read_text())[str(s)]
    assert phase['sha']==(root/str(s)/'ready').read_text()
    folder,prefix = source(resume)
    r = read(s)
    band,d = BANDS[phase['band']],phase['delay']
    for i in indices:
        z = grid(s,i,folder,prefix)
        base = passes(s,i,folder,prefix)
        words = union(z,base,band,r.frequency,PAIRS[s])
        yield i,z,words,band,r.frequency,d,phase['shifts'][str(i)]


if __name__=='__main__':
    frozen = {s:freeze((s,*rest)) for s,*rest in CASES}
    with (WORK/'phase.json').open('x') as output:
        json.dump(frozen,output,sort_keys=True)
