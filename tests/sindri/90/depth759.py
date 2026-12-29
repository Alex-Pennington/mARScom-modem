"""Profile and timing oracle contrasts on the 758 positive minima."""
import inspect
from pathlib import Path
import sys

import floor758 as sim


def invert(obs,loc,floor):
    assert 0<floor<=1 and 1200<=loc<=len(obs)-1200
    y = obs[:]
    for k in range(-1200,1200):
        g = floor+(1-floor)*math.sin(abs(k)*math.pi/2400)
        y[loc+k] = clamp(obs[loc+k]/g)
    return y


TRIAL = """
        if rms!=4:
            continue
        raw,rc = decode(xobs)
        wrong = errors(raw,a.truth)
        assert pins[(a.seed,label)]==(len(wrong),rc,new)
        if cache:
            with open(Path(cache)/f'{a.seed}-{label}.npz','xb') as f:
                np.savez(f,observed=xobs)
        if label not in ('01','03','06','30'):
            continue
        actual = start+1200
        tests = [('known',invert(xobs,actual,floor))]
        if new is not None:
            tests += [('timed',invert(xobs,new,floor)),
                      ('zero',conditional(xobs,actual,banks))]
        for method,pcm in tests:
            payload,clean = decode(pcm)
            bad = errors(payload,a.truth)
            print('depth',a.seed,label,method,len(bad),len(bad-wrong),clean,
                  None if new is None else new-actual,flush=True)
"""


def baseline(log):
    sim.check(log)
    pins = {}
    for line in log.read_text().splitlines():
        if line.startswith('floor '):
            _,seed,arm,flag,count,clean,*rest = line.split()
            pins[int(seed),arm] = int(count),int(clean),int(rest[-1]) if int(flag) else None
    return pins


def run(repo,job,timing,fixed,log,cache=None):
    records = baseline(log)
    if cache:
        cache.mkdir()
    # The timing generator also has a pins dictionary. Keep these records separate.
    old = sim.noise737.old
    old.DRIVER = ('replay='+repr(records)+'\ncache='+repr(str(cache) if cache else None)
                  +'\n'+inspect.getsource(invert)+old.DRIVER)
    sim.TRIAL = TRIAL.replace('pins[','replay[')
    sim.run(repo,job,timing,fixed)


def check(log,results):
    records = baseline(log)
    pending = {(s,a,m) for (s,a),(_,_,pos) in records.items() if a in ('01','03','06','30')
               for m in (('known','timed','zero') if pos is not None else ('known',))}
    groups = {}
    for line in results.read_text().splitlines():
        if not line.startswith('depth '):
            continue
        _,seed,arm,method,b,n,c,delta = line.split()
        pending.remove((int(seed),arm,method))
        pos = records[int(seed),arm][2]
        assert delta==str(None if pos is None else pos-19516)
        bits,new,clean = map(int,(b,n,c))
        assert 0<=new<=bits and clean in (0,1)
        groups.setdefault((method,pos is not None),[]).append(
            [bits==0,bits,new,clean and bits>0,clean and bits==0])
    assert not pending
    for name,rows in groups.items():
        print(*name,len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
