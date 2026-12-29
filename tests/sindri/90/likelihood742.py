"""Test covariance-based localization of a deep synthetic fade, timing only."""
import inspect
from pathlib import Path
import sys

import numpy as np

import noise737
from check737 import audit

FRESH = [('clean' if k % 2 else 'noise', 7420100+k) for k in range(1, 5)]
ARMS = ('full', 'low', 'short', '30', 'early', 'center', 'late')


def models():
    t = np.arange(-32, 33)
    tau = (t[:, None]-t)/48000
    u = tau*2400
    # Raised cosine autocorrelation after root raised cosine shaping.
    den = 1-(2*.35*u)**2
    assert np.min(np.abs(den)) > 1e-6
    rho = np.sinc(u)*np.cos(np.pi*.35*u)/den*np.cos(2*np.pi*1800*tau)
    eye = np.eye(t.size)
    cov = 8000**2*rho+900**2*eye
    result = {}
    for k in range(-6, 7):
        g = np.sin(np.pi*np.abs(t-k)/2400)
        obs = g[:, None]*cov*g+4**2*eye
        lower = np.linalg.cholesky(obs)
        white = np.linalg.solve(lower, eye)
        np.testing.assert_allclose(white@obs@white.T, eye, atol=1e-10, rtol=0)
        result[k] = white, 2*np.log(np.diag(lower)).sum()
    return result


def select(pcm, initial, bank):
    if initial is None:
        return None, None
    segment = np.asarray(pcm[initial-32:initial+33], dtype=float)
    ranked = []
    for k, (white, logdet) in bank.items():
        r = white@segment
        ranked.append((float(r@r+logdet), abs(k), k))
    ranked.sort()
    return initial+ranked[0][2], ranked[1][0]-ranked[0][0]


def run(repo, job, timing):
    audit(timing)
    pins = {}
    for row in timing.read_text().splitlines():
        seed, name, rms, *v = row.split()
        pins[int(seed), name, int(rms)] = [None if z=='None' else int(z) for z in v[:4]]
    assert not {s for _,s in FRESH}.intersection(s for s, _, _ in pins)
    noise737.CASES = noise737.CASES+FRESH
    noise737.old.DRIVER = ('import numpy as np\npins='+repr(pins)+'\n'
                           +inspect.getsource(models)+inspect.getsource(select)
                           +'bank=models()\n'+noise737.old.DRIVER)
    prefix, mark, _ = noise737.TRIAL.partition('        def offset(t):')
    assert mark
    noise737.TRIAL = prefix+"""
        key = a.seed,label,rms
        if key in pins:
            assert pins[key] == [center,coarse,before,after]
        choice, gap = select(xobs,after,bank)
        print('fit',*key,center,after,choice,gap,flush=True)
"""
    noise737.run(repo, job)


def check(timing, log):
    audit(timing)
    expected = [r.split()[:4]+[r.split()[6]] for r in timing.read_text().splitlines()]
    true = dict(early=19116, center=19516, late=19916)
    expected += [[str(s), arm, str(rms), str(true.get(arm))]
                 for _,s in FRESH for arm in ARMS for rms in (0,1,4)]
    rows = [r.split()[1:] for r in log.read_text().splitlines() if r.startswith('fit ')]
    groups = {}
    for pin, row in zip(expected, rows, strict=True):
        assert row[:len(pin)] == pin
        seed, name, rms, center, old, new, gap = row
        assert (old=='None') == (new=='None') == (gap=='None')
        if old!='None':
            assert abs(int(new)-int(old)) <= 6 and np.isfinite(float(gap)) and float(gap)>=0
        groups.setdefault((seed[:3],rms), []).append(row)
    for group, data in groups.items():
        fades = [r for r in data if r[3]!='None']
        controls = [r for r in data if r[3]=='None']
        assert (len(fades),len(controls)) == ((2,0) if group[0]=='736' else (12,16))
        false = sum(r[5]!='None' for r in controls)
        errors = [(int(a)-int(c),int(b)-int(c)) for *_,c,a,b,_ in fades if a!='None']
        print(*group, 'missing/false',len(fades)-len(errors),false,'exact old/new',
              *(sum(p[i]==0 for p in errors) for i in (0,1)),
              'gain/loss',sum(a!=0 and b==0 for a,b in errors),
              sum(a==0 and b!=0 for a,b in errors),
              'abs sum/max',sum(abs(b) for a,b in errors),max((abs(b) for a,b in errors),default=None))
        for seed,name,rms,c,a,b,gap in fades:
            if b!=c:
                print('miss', seed,name,rms,c,a,b,gap)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
