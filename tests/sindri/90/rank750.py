"""Ideal synchronization diagnostic. Never substitute references for candidate bytes."""
import inspect
from pathlib import Path
import sys

import mean748
import neighbors745 as prior
from shift656 import replace_once

KEYS = {(7420102,'early',4): 'failure', (7440104,'late',1): 'failure',
        (7440104,'late',4): 'failure', (7370101,'center',1): 'gain',
        (7370101,'center',4): 'gain',
        **{(7440101,'late',r): 'control' for r in (0,1,4)}}


def rank(obs, loc, candidates):
    t = np.arange(-1201,1202)
    measured = np.asarray(obs,dtype=float)[loc+t]
    scores = {}
    for payload in dict.fromkeys(candidates):
        rate, rendered = transmit(payload,False)
        assert rate==48000 and len(rendered)==len(obs)
        segment = np.asarray(rendered,dtype=float)[loc+t]
        costs = []
        for shift in (-1,0,1):
            g = np.sin(np.pi*np.minimum(abs(t-shift),1200)/2400)
            variance = (900*g)**2+4**2+1/12
            costs.append(float(np.sum((measured-g*segment)**2/variance)))
        scores[payload] = min(costs)
    ordered = sorted(scores,key=scores.get)
    gap = None if len(ordered)==1 else scores[ordered[1]]-scores[ordered[0]]
    return (None if gap==0 else ordered[0]), gap


REPLAY = """
        options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
        payloads,clean = zip(*options)
        winner,gap = rank(xobs,new,payloads)
        reverse,gap2 = rank(xobs,new,reversed(payloads))
        assert winner==reverse and gap==gap2
        print('rank',group,*key,len(set(payloads)),int(a.truth in payloads),
              int(winner==a.truth),int(winner is None),*clean,gap,flush=True)
"""


def run(repo,job,timing,fixed,saved,fresh):
    original = prior.selected

    def subset(*args):
        pins = original(*args)
        return {k:(label,*pins[k][1:]) for k,label in KEYS.items()}

    prior.selected = subset
    prefix, marker, _ = prior.REPLAY.partition('        raw, stockclean')
    assert marker
    prior.REPLAY = prefix+REPLAY
    prior.replay738.HELPER = replace_once(prior.replay738.HELPER,
        'return errors, int(event', 'return payload, int(event')
    prior.replay738.HELPER += inspect.getsource(mean748.conditional)+inspect.getsource(rank)
    prior.run(repo,job,timing,fixed,saved,fresh)


def check(log):
    pending = KEYS.copy()
    for line in log.read_text().splitlines():
        if not line.startswith('rank '):
            continue
        _,group,s,arm,q,n,hit,win,tie,a,b,c,gap = line.split()
        assert pending.pop((int(s),arm,int(q)))==group
        assert {a,b,c,hit,win,tie} <= {'0','1'} and int(win)<=int(hit)
        assert 1<=int(n)<=3 and (gap=='None')==(n=='1')
        assert gap=='None' or float(gap)>=0
        assert (tie=='1')==(gap!='None' and float(gap)==0)
        print(line)
    assert not pending


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
