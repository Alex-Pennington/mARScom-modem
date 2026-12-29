"""Test a single global soft minimum with independently fitted shared channel taps."""
import inspect
from pathlib import Path
import sys

from floor758 import errors
import rank768
import replay738
import soft671 as base
import stress766
from taps767 import score
from shift656 import replace_once

FRESH = list(range(7690101,7690105))

EXAMINE = """
    if a.seed not in fresh:
        with np.load(Path(cache)/f'{a.seed}-{arm}.npz',allow_pickle=False) as f:
            assert np.array_equal(pcm,f['observed'])
    soft = {}
    raw,clean = decode(pcm)
    assert soft['whole']==soft['stream']
    llr = soft['whole']
    assert all((v<0)==bool(raw[i//8]&(1<<(i%8))) for i,v in enumerate(llr))
    m = np.abs(llr)
    minima = np.flatnonzero(m==min(m))
    selected = raw
    j,delta = -1,0.
    if clean and len(minima)==1:
        j = int(minima[0])
        other = bytearray(raw)
        other[j//8] ^= 1<<(j%8)
        waves = []
        for data in (raw,bytes(other)):
            rate,w = transmit(data,False)
            assert rate==fs and len(w)==len(pcm)
            waves.append(w)
        delta = tap_score(np.asarray(pcm,dtype=float),np.asarray(waves,dtype=float))
        assert np.isfinite(delta)
        if delta>0:
            selected = bytes(other)
    before,after = errors(raw,target),errors(selected,target)
    assert (before^after)==({j} if delta>0 else set())
    print('global',a.seed,arm,clean,len(minima),j,delta,len(before),len(after),
          len(after-before),len(before-after),int(j in before),flush=True)
"""


def run(repo,job,cache):
    base.CASES = [(f'noise/C12800US/hold{s}',s) for s in stress766.SEEDS+FRESH]
    base.TRACE = rank768.TRACE
    prefix,sep,_ = base.COMPARE.partition('        selected, =')
    assert sep
    base.COMPARE = prefix+rank768.COMPARE
    helper = replace_once(replay738.HELPER,'return errors, int(event','return payload, int(event')
    start,sep,_ = stress766.START.partition("    if arm=='aligned' and a.seed==7610104:")
    assert sep
    base.DRIVER = ('import numpy as np\ncache='+repr(str(cache))+'\nfresh='+repr(FRESH)+'\n'
                   +helper+replace_once(inspect.getsource(score),'def score(','def tap_score(')+inspect.getsource(errors)+start+EXAMINE)
    compile(base.DRIVER,'global769','exec')
    base.run(repo,job)


def check(log):
    pending = {(s,k) for s in stress766.SEEDS+FRESH for k in stress766.ARMS}
    groups = {}
    for line in log.read_text().splitlines():
        label,s,k,c,n,j,d,b,a,g,r,hit = line.split()
        pending.remove((int(s),k))
        c,n,j,b,a,g,r,hit = map(int,(c,n,j,b,a,g,r,hit))
        assert label=='global' and c in (0,1) and 1<=n<=1920
        assert (j>=0)==bool(c and n==1) and -1<=j<1920
        assert a-b==g-r and g+r==int(float(d)>0) and r==hit*(g+r)
        if s[:3]!='769':
            assert c and b==int(s=='7660103' or (s=='7610104' and k!='advance'))
        groups.setdefault(s[:3],[]).append([c,n==1,b==0,a==0,b>0 and a==0,
            b==0 and a>0,g,r,hit,int(s=='7610104' and k!='advance' and a>0)])
    assert not pending
    for group,rows in groups.items():
        print(group,len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
