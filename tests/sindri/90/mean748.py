"""Conditional central reconstruction using the six frozen timing covariances."""
import inspect
from pathlib import Path
import sys

import neighbors745 as prior


def conditional(obs, loc, models):
    x = repair(obs, loc)
    t = np.arange(-32,33)
    u = (t[:,None]-t)*2400/48000
    rho = (np.sinc(u)*np.cos(np.pi*.35*u)*np.cos(2*np.pi*.75*u)
           /(1-(2*.35*u)**2))
    g = np.sin(np.pi*np.abs(t)/2400)
    local = np.asarray(obs[loc-32:loc+33], dtype=float)
    values, log_weights = [], []
    for bank,(pre,post) in zip(models, [(p,q) for p in (0,900) for q in (0,1,4)], strict=True):
        white, logdet = bank[0]
        cross = (8000**2*rho+pre**2*np.eye(65))*g
        cov = g[:,None]*cross+(post**2+1/12)*np.eye(65)
        z = white@local
        mean = cross[29:36]@white.T@z
        direct = cross[29:36]@np.linalg.solve(cov,local)
        np.testing.assert_allclose(mean,direct,atol=1e-4,rtol=0)
        values.append(mean)
        log_weights.append(-.5*(logdet+z@z))
    weights = np.exp(np.array(log_weights)-max(log_weights))
    for i,v in enumerate(np.average(values,axis=0,weights=weights), loc-3):
        x[i] = clamp(float(v))
    return x


COMPARE = """
        for arm,loc in [('estimate',new),('truth',center)]:
            if arm=='truth' and new==center:
                continue
            old, co = decode(fitted(xobs,loc))
            test, ct = decode(conditional(xobs,loc,banks))
            print('mean',group,*key,arm,len(old),len(test),len(test-old),
                  len(old-test),len(test-raw),co,ct,flush=True)
"""


def run(repo, job, timing, fixed, saved, fresh):
    prefix, sep, _ = prior.REPLAY.partition('        candidates =')
    assert sep
    prior.REPLAY = prefix+COMPARE
    prior.replay738.HELPER += inspect.getsource(conditional)
    prior.run(repo, job, timing, fixed, saved, fresh)


def check(baseline, log):
    expected = {}
    for line in baseline.read_text().splitlines():
        if not line.startswith('neighbor '):
            continue
        _,group,s,arm,q,*v = line.split()
        shift,_,_,*data = map(int,v)
        expected[group,s,arm,q,'estimate'] = data[1], data[4]
        if shift:
            expected[group,s,arm,q,'truth'] = data[1-shift], data[4-shift]
    assert len(expected)==27
    groups = {}
    for line in log.read_text().splitlines():
        if not line.startswith('mean '):
            continue
        _,group,s,arm,q,choice,*v = line.split()
        old,new,added,removed,vsstock,co,ct = map(int,v)
        assert expected.pop((group,s,arm,q,choice))==(old,co)
        assert new-old==added-removed and 0<=added<=new and 0<=removed<=old
        assert 0<=vsstock<=new and ct in (0,1)
        for mode in (['estimate','truth'] if group=='control' else [choice]):
            groups.setdefault(mode,[]).append([old==0,new==0,old>0 and new==0,
                old==0 and new>0,old,new,added,vsstock,new>0 and ct,co!=ct])
    assert not expected
    for mode,data in groups.items():
        assert len(data)==15
        print(mode,len(data),*map(sum,zip(*data)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
