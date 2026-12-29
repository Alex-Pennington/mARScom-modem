# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit 603h decisions on selected wrongs, matched repairs and exact controls."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from train603c import capture, ramp, instrument, encode, ablate, closed, rake
from width603g import ROOT


def collect(out, dest):
    dest.mkdir()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for seed,arm in [(29120113,-1),(29120114,1),(29120114,-1),(29120114,0)]:
            bits, base, noise, start = ramp.fixture(out,work,seed)
            x = ramp.fourier(base,ramp.delay(len(base),start,arm))[0] if arm else base
            z = capture(out,work,x+noise,allow_call=True)
            assert z['fields'][:4]==[1,1,1,240]
            np.savez_compressed(dest/f'{seed}-{arm}.npz',bits=bits,**z)


def examine(z):
    original = z['train']
    assert np.array_equal(original,encode(z['words'][0]))
    soft = rake(z['corr'],z['used'],original)
    assert np.max(abs(soft-z['soft'][1]))<1e-10
    assert np.array_equal(closed(soft),z['words'][1])
    x = z['corr'][np.arange(40),:,original][:,[6,8]]
    d = abs(np.arange(40)[:,None]-np.arange(40))
    w = np.maximum(9-d,0).astype(float)
    np.fill_diagonal(w,0)
    g = (w/w.sum(axis=1,keepdims=True))@x
    delta = (abs(x)**2-abs(x-g)**2).sum(axis=0)
    if 'quality' not in z:
        print('scores',delta.round(3),'ablations',ablate(z))
        return
    q,alt = z['quality'][1], z['alt'][1]
    pick = 0
    if .25<=q<.32 and not alt and max(delta)>0 and delta[0]!=delta[1]:
        pick = -1 if delta[0]>delta[1] else 1
    actual = (z['delivered']!=z['bits']).reshape(6,40).sum(axis=1)
    err = (z['words']!=z['bits'][40:80]).sum(axis=1)
    print('blocks',actual,'stages',err,'quality',round(q,6),'alt',int(alt),'call',int(z['called']),
          'scores',delta.round(3),'pick',pick,'ablations',ablate(z),flush=True)


def main(old, fresh, controls, dest):
    for path in [old/'29120102-fourier.npz',fresh/'29120104--1.npz',controls/'minus.npz',
                 controls/'plus.npz',*[dest/f'{s}-{a}.npz' for s,a in [(29120113,-1),(29120114,1),(29120114,-1),(29120114,0)]]]:
        print(path.stem,end=' ')
        with np.load(path) as z:
            examine(z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    paths = list(map(Path,sys.argv[1:5]))
    if sys.argv[5:] == ['capture']:
        with TemporaryDirectory() as folder:
            out = Path(folder)
            ramp.build(ROOT,out)
            instrument(out)
            collect(out,paths[-1])
    main(*paths)
