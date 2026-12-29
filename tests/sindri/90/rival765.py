"""Compare a single tail alternative by re-rendering, without changing receiver output."""
import inspect
from pathlib import Path
import sys

import fit740
import flat761
import floor758
import replay738
import soft671 as base
import tail764
from shift656 import replace_once

FRESH = [7650101,7650102,7650103,7650104]


def compare_bit(pcm, raw, likelihoods):
    llr = np.abs(likelihoods[:384])
    indexes = np.flatnonzero(llr==llr.min())
    if len(indexes)!=1:
        return raw,-1,None,None
    j = 1536+int(indexes[0])
    other = bytearray(raw)
    other[j//8] ^= 1<<(j%8)
    rival = bytes(other)
    waves = []
    for data in (raw,rival):
        rate,rendered = transmit(data,False)
        assert rate==48000 and len(rendered)==len(pcm)
        waves.append(np.asarray(rendered,dtype=float))
    same = waves[0]==waves[1]
    assert not same.all()
    t = np.flatnonzero(np.lib.stride_tricks.sliding_window_view(same,49).all(axis=1))+24
    obs = np.asarray(pcm,dtype=float)
    target_pcm = obs[t]
    fits = []
    for lag in range(-24,25):
        x = waves[0][t+lag]
        energy = x@x
        if energy>0:
            gain = (x@target_pcm)/energy
            if gain>0:
                diff = gain*x-target_pcm
                fits.append((diff@diff,lag,gain))
    fits.sort()
    if not fits or (len(fits)>1 and fits[0][0]==fits[1][0]):
        return raw,j,None,None
    _,lag,gain = fits[0]
    idx = np.flatnonzero(~same)
    assert min(idx)>=24 and max(idx)<len(obs)-24
    scores = [np.sum((obs[idx-lag]-gain*x[idx])**2) for x in waves]
    return (rival if scores[1]<scores[0] else raw),j,lag,float(scores[0]-scores[1])


DRIVER = """
target = a.truth
fs = 48000
if a.seed in fresh:
    rate,x = transmit(target,False)
    assert rate==fs
    source = channel(x,fs)
    rng = random.Random(a.seed+37000000)
    draw = [rng.gauss(0,1) for _ in source]
for arm in (['full','low','000'] if a.seed==7610104 else ['full','low']):
    if a.seed in fresh:
        y = source if arm=='full' else array.array('h',(clamp(v/4) for v in source))
        pcm = array.array('h',(clamp(v+4*w) for v,w in zip(y,draw,strict=True)))
    else:
        with np.load(Path(cache)/f'{a.seed}-{arm}.npz',allow_pickle=False) as f:
            pcm = array.array('h',f['observed'].tolist())
        if arm=='000':
            pcm = fitted(pcm,zero_loc)
    soft = {}
    raw,clean = decode(pcm)
    assert soft['whole']==soft['stream']
    llr = soft['whole'][3:]
    for k in range(384):
        assert (llr[k]<0)==bool((raw[192+k//8]>>(k%8))&1)
    selected,j,lag,delta = compare_bit(pcm,raw,llr)
    before,after = errors(raw,target),errors(selected,target)
    assert (before^after)==({j} if selected!=raw else set())
    print('rival',a.seed,arm,j,lag,delta,clean,len(before),len(after),
          len(after-before),len(before-after),flush=True)
"""


def run(repo,job,cache):
    with flat761.np.load(cache/'7610104-000.npz',allow_pickle=False) as f:
        (loc,minimum),gap = flat761.compare(f['observed'])
        assert gap>0 and minimum==0
    base.CASES = [(('clean' if s%2 else 'noise')+f'/C12800US/hold{s}',s)
                  for s in flat761.SEEDS+FRESH]
    base.TRACE = tail764.TRACE
    prefix,sep,_ = base.COMPARE.partition('        selected, =')
    assert sep
    base.COMPARE = prefix+tail764.COMPARE
    helper = replace_once(replay738.HELPER,'return errors, int(event','return payload, int(event')
    kernel,_ = fit740.design()
    base.DRIVER = ('import numpy as np\ncache='+repr(str(cache))+'\nfresh='+repr(FRESH)
                   +'\nweights='+repr(kernel.tolist())+'\nzero_loc='+repr(loc)+'\n'
                   +helper+inspect.getsource(fit740.fitted)+inspect.getsource(floor758.errors)
                   +inspect.getsource(compare_bit)+DRIVER)
    compile(base.DRIVER,'rival765','exec')
    base.run(repo,job)


def check(log):
    pending = {(s,k) for s in flat761.SEEDS+FRESH for k in ('full','low')}|{(7610104,'000')}
    groups = {}
    for line in log.read_text().splitlines():
        _,s,k,j,lag,delta,c,b,a,g,r = line.split()
        pending.remove((int(s),k))
        j,c,b,a,g,r = map(int,(j,c,b,a,g,r))
        assert g+r<=1 and a-b==g-r and c in (0,1)
        assert j==-1 or 1536<=j<1920
        assert (delta is not None and delta!='None' and float(delta)>0)==bool(g+r)
        if s=='7610104':
            assert b==int(k!='000') and j==1768 and c
        groups.setdefault(s[:3],[]).append([j!=-1,b==0,a==0,b>0 and a==0,
            b==0 and a>0,g,r,c and b>0,c and a>0])
    assert not pending
    for label,data in groups.items():
        print(label,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
