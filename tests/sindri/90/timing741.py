"""Compare nearby integer centers on a common sample window, before decoding."""
from pathlib import Path
import inspect
import sys

import numpy as np

import noise737
from check737 import audit


def residuals():
    t = np.arange(-8, 9)
    poly = np.vander(t/8, 4, increasing=True)
    rows = {}
    for shift in range(-6, 7):
        basis = poly*np.sin(np.pi*np.abs(t-shift)/2400)[:, None]
        residual = np.eye(len(t))-basis@np.linalg.pinv(basis)
        np.testing.assert_allclose(residual@basis, 0, atol=1e-14)
        rows[shift] = residual.tolist()
    return rows


def estimate(x, initial):
    if initial is None:
        return None
    y = x[initial-8:initial+9]

    def score(k):
        return sum(math.fsum(a*b for a, b in zip(r, y))**2 for r in matrices[k])

    return initial+min(matrices, key=lambda k: (score(k), abs(k), k))


def run(repo, job, timing):
    audit(timing)
    pins = {}
    for row in timing.read_text().splitlines():
        seed, name, rms, *v = row.split()
        pins[int(seed), name, int(rms)] = [None if z=='None' else int(z) for z in v[:4]]
    noise737.old.DRIVER = ('pins='+repr(pins)+'\nmatrices='+repr(residuals())+'\n'
                           +inspect.getsource(estimate)+noise737.old.DRIVER)
    prefix, mark, _ = noise737.TRIAL.partition('        def offset(t):')
    assert mark
    noise737.TRIAL = prefix+"""
        assert pins[a.seed,label,rms] == [center,coarse,before,after]
        print("timing",a.seed,label,rms,center,after,estimate(xobs,after),flush=True)
"""
    noise737.run(repo, job)


def check(timing, log):
    audit(timing)
    output = [r.split()[1:] for r in log.read_text().splitlines() if r.startswith('timing ')]
    groups = {'prior': [], '0': [], '1': [], '4': []}
    for orig, out in zip(timing.read_text().splitlines(), output, strict=True):
        pin = orig.split()
        assert out[:5] == pin[:4]+[pin[6]]
        groups['prior' if pin[0].startswith('736') else pin[2]].append(out)
    for key, data in groups.items():
        fades = [r for r in data if r[3] != 'None']
        assert len(fades) == (2 if key=='prior' else 12)
        assert all(r[4:] == ['None', 'None'] for r in data if r[3]=='None')
        errors = [(int(a)-int(c),int(b)-int(c)) for *_,c,a,b in fades]
        print('group', key, 'exact before/after', *(sum(p[i]==0 for p in errors) for i in (0,1)),
              'gain/loss', sum(a!=0 and b==0 for a,b in errors),
              sum(a==0 and b!=0 for a,b in errors),
              'absolute sum/max',sum(abs(b) for a,b in errors),max(abs(b) for a,b in errors))
        for row,(a,b) in zip(fades, errors):
            if a or b:
                print(*row[:3], a, b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1] == 'check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
