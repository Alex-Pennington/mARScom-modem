"""Directional power-screen diagnostic on paired pre-noise fades. No release changes."""
from collections import Counter
from contextlib import contextmanager, chdir
from hashlib import sha256
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from arm770 import PINS
from floor758 import errors
from power773 import ratio
from taps767 import score


@contextmanager
def local(bundle):
    files = dict(PINS, **{
        'task.py':'b26738a6eb4221243ec120df104de6264bdc0fcce530ae9b0fba25d6e494c8af',
        'filters.py':'ea894a3486ac164b5447e7176cd2c17840ccdeac957b2950f6ca092aa698137a'})
    for name,pin in files.items():
        assert sha256((bundle/name).read_bytes()).hexdigest()==pin
    prefix,sep,_ = (bundle/'task.py').read_text().partition('short=a.truth[:120]')
    assert sep and prefix.count('a = setup(True)')==1
    with TemporaryDirectory() as tmp, chdir(tmp):
        a = SimpleNamespace(work_dir=Path(tmp))
        ns = dict(__file__=str(bundle/'task.py'),a=a)
        exec(compile(prefix.replace('a = setup(True)',''),'local observer','exec'),ns)
        yield a,ns


def fade(x, floor, start=18316):
    data = x[:]
    for i in range(2400):
        j = start+i
        data[j] = round(x[j]*(floor+(1-floor)*abs(np.cos(np.pi*i/2400))))
    return data


def audit(ns,a,pcm):
    raw,soft,clean,variant = ns['observe'](pcm,1920)
    row = ns['compare'](pcm,raw,soft,clean,variant)
    old = errors(raw,a.truth)
    assert set(row['errors'])==old
    bit = row['test']
    after = bytearray(raw)
    delta = 0.
    if bit>=0:
        after[bit//8] ^= 1<<(bit%8)
        waves = np.array([ns['render'](v) for v in (raw,after)],dtype=float)
        delta = score(np.array(pcm,dtype=float),waves)
        qr = sum(x-y for x,y,_,_ in row['segments'])
        assert np.isclose(qr,delta,rtol=1e-8,atol=.01)
        if delta<=0:
            after = raw
    assert sha256(after).hexdigest()==row['selected']
    return clean,old,errors(after,a.truth),bit,delta


def run(bundle):
    groups = {}
    with local(bundle) as (a,ns):
        for seed in range(7740101,7740105):
            a.seed = seed
            a.truth = random.Random(seed).randbytes(240)
            x = ns['render'](a.truth)
            seen = set()
            for floor in (1.,0.,.25,.50):
                y = ns['channel'](fade(x,floor),'aligned')
                assert y.tobytes() not in seen
                seen.add(y.tobytes())
                r = ratio(np.asarray(y,dtype=float))
                flag = r<.25
                clean,old,new,j,d = audit(ns,a,y)
                if floor==1:
                    intact = old
                print(seed,floor,round(r,6),int(flag),int(clean),len(old),len(new),
                      len(old-intact),len(old&intact),j,round(d,2),len(new-old),flush=True)
                groups.setdefault(floor,Counter()).update(
                    pairs=1,clean=int(clean),flags=int(flag),stock=int(not old),
                    shadow=int(not new),stock_bits=len(old),shadow_bits=len(new),
                    gains=int(bool(old) and not new),losses=int(not old and bool(new)),
                    added=len(new-old),removed=len(old-new),
                    unflagged_added=int(not flag)*len(new-old))
    for k,c in groups.items():
        print(k,dict(c))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
