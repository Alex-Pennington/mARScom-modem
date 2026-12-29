"""Check whether waveform preferences survive a change of payload context."""
from ast import literal_eval
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from cone993 import flip
from fixed983 import cost, fit, impair, packed, render, wave
from fresh1003 import records
from support929 import observe

PINS = {'10030101-intact':'b919883d301f0ef5','10030101-noise':'35eb7acb84ff75be',
        '10030102-intact':'59f2389dea44fda7','10030102-noise':'799fb915c684204e'}


def masks(log):
    pool = defaultdict(set)
    for line in log.read_text().splitlines():
        if line.startswith('witness '):
            for _,key,bits in literal_eval(line[8:]):
                if key in PINS and key.endswith('-noise'):
                    assert sorted(set(bits)) == bits and min(bits) >= 630 and max(bits) < 720
                    pool[key.split('-')[0]].add(tuple(bits))
    return pool


def run(root,d,fresh,log):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    pool = masks(log)
    for key,truth,v,_ in records(fresh):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),truth=packed(truth),sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))[kind]
        assert core.sha(raw)[:16] == PINS[key]
        y = np.frombuffer(raw,dtype='<i2').astype(float)
        early,_,_ = observe(v.tolist(),1920)
        timing = fit(y,wave(root,d,early))
        assert max(abs(timing[0]+t*timing[1]*1e-6) for t in (0,len(y)-1)) < .01
        errors = {j for j,(a,b) in enumerate(zip(early,truth,strict=True)) if a != b}
        def residual(word):
            x = impair(wave(root,d,word),*timing)
            return cost(y[32:-32],x[32:-32],len(y))
        base = residual(truth)
        original = residual(early) if errors else base
        grades = []
        for positions in sorted(pool[seed]):
            oracle = residual(flip(truth,positions))-base
            stock = residual(flip(early,positions))-original if errors else oracle
            fixed,added = len(errors.intersection(positions)),len(set(positions)-errors)
            assert min(abs(oracle),abs(stock)) > 1
            grades.append((stock,fixed,added))
            print('mask',key,positions,round(oracle),round(stock),fixed,added)
        preferred = [(x,f,a) for x,f,a in grades if x < 0]
        print('summary',key,len(errors),len(grades),len(preferred),
              sum(a > 0 for _,f,a in preferred),sum(a >= f for _,f,a in preferred),
              min(grades),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
