# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove the known synthetic noise window and examine disjoint 1003 controls."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from expand1046 import expand
from halves1045 import (run, errors, packed, observe, render, contest, SimpleNamespace)
from fresh1003 import records
from context1006 import PINS
from three967 import three


def full(raw):
    x = np.frombuffer(raw,dtype='<i2')
    assert len(x)==792240
    return x.astype(float)


def inspect(seed,words,waves):
    if seed!=9400101:
        return
    for j in (2,3):
        diff = (waves[j]-waves[0])**2
        assert len(errors(words[0],words[j]))==1
        print('fraction',j,diff[254400:283200].sum()/diff.sum(),
              np.flatnonzero(diff)[[0,-1]],flush=True)


def controls(root,d,fresh):
    import core
    for key,bits,v,_ in records(fresh):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),truth=packed(bits),sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))[kind]
        assert core.sha(raw)[:16]==PINS[key]
        early = packed(observe(v.tolist(),1920)[0])
        terminal,tied = three(v[:3840].tolist())
        words = list(dict.fromkeys([early,*terminal]))
        waves = [full(render(root,d,w,())) for w in words]
        winner,_ = contest(full(raw),waves)
        print(key,'tied',tied,'errors',[len(errors(args.truth,w)) for w in words],
              'index before tie check',winner,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,cache,held,fresh = map(Path,sys.argv[1:])
    with TemporaryDirectory() as tmp:
        run(root.resolve(),Path(tmp),cache,held,expand,full,inspect)
        controls(root.resolve(),Path(tmp),fresh)
