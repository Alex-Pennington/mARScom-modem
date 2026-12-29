"""Average corrected PCM at the three nearby timings before decoding."""
import inspect
from pathlib import Path
import sys

import mean748
import neighbors745 as prior


def average(obs, loc, banks):
    local = np.asarray(obs[loc-32:loc+33], dtype=float)
    scores, waves = [], []
    for k in (-1,0,1):
        terms = []
        for bank in banks:
            white, logdet = bank[k]
            z = white@local
            terms.append(-.5*(logdet+z@z))
        scores.append(np.logaddexp.reduce(terms))
        waves.append(conditional(obs,loc+k,banks))
    weights = np.exp(np.array(scores)-max(scores))
    weights /= weights.sum()
    assert np.all(weights>=0) and abs(weights.sum()-1)<1e-12
    span = slice(loc-1201,loc+1201)
    values = np.average([v[span] for v in waves],weights=weights,axis=0)
    result = obs[:]
    result[span] = array.array('h',map(clamp,values))
    assert len(result)==len(obs)
    return waves[1],result


COMPARE = """
        one,blend = average(xobs,new,banks)
        old,co = decode(one)
        test,ct = decode(blend)
        print('average',group,*key,len(old),len(test),len(test-old),len(old-test),
              len(test-raw),co,ct,flush=True)
"""


def run(repo, job, timing, fixed, saved, fresh):
    prefix, sep, _ = prior.REPLAY.partition('        candidates =')
    assert sep
    prior.REPLAY = prefix+COMPARE
    prior.replay738.HELPER += inspect.getsource(mean748.conditional)+inspect.getsource(average)
    prior.run(repo, job, timing, fixed, saved, fresh)


def check(baseline, log):
    expected = {}
    for line in baseline.read_text().splitlines():
        if line.startswith('mean '):
            _,group,s,arm,q,choice,_,new,_,_,_,_,flag = line.split()
            if choice=='estimate':
                key = group,s,arm,q
                assert key not in expected
                expected[key] = int(new),int(flag)
    assert len(expected)==15
    data = []
    for line in log.read_text().splitlines():
        if not line.startswith('average '):
            continue
        _,group,s,arm,q,*v = line.split()
        old,new,added,removed,stock,co,ct = map(int,v)
        assert expected.pop((group,s,arm,q))==(old,co)
        assert new-old==added-removed and 0<=added<=new and 0<=removed<=old
        assert 0<=stock<=new and ct in (0,1)
        data.append([old==0,new==0,old>0 and new==0,old==0 and new>0,
                     old,new,added,stock,new>0 and ct,co!=ct])
    assert not expected
    print('average',len(data),*map(sum,zip(*data)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
