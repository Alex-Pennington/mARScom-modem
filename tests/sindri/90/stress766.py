"""Keep native events fixed and compare a single rival under channel perturbations."""
from pathlib import Path
import sys

import rival765 as trial
from shift656 import replace_once

SEEDS = [7610104,7660101,7660102,7660103,7660104]
ARMS = ('aligned','advance','delay','echo')

START = """
target = a.truth
fs,x = transmit(target,False)
assert fs==48000
rng = random.Random(a.seed+37000000)
draw = [rng.gauss(0,1) for _ in x]
seen = set()
for arm in ('aligned','advance','delay','echo'):
    signal_pcm = np.asarray(x,dtype=float).copy()
    if arm=='echo':
        signal_pcm[20:] += .25*signal_pcm[:-20].copy()
    elif arm!='aligned':
        t = np.arange(-32,33)
        shift = .45 if arm=='delay' else -.45
        taps = np.sinc(t-shift)*np.kaiser(65,8.6)
        taps /= taps.sum()
        assert abs(t@taps-shift)<.001
        signal_pcm = np.convolve(signal_pcm,taps,'same')
    source = channel(array.array('h',map(clamp,signal_pcm)),fs)
    pcm = array.array('h',(clamp(v+4*w) for v,w in zip(source,draw,strict=True)))
    assert sha(pcm.tobytes()) not in seen
    seen.add(sha(pcm.tobytes()))
    if arm=='aligned' and a.seed==7610104:
        with np.load(Path(cache)/'7610104-full.npz',allow_pickle=False) as f:
            assert np.array_equal(pcm,f['observed'])
"""


def run(repo,job,cache,folder):
    folder.mkdir()
    base = trial.base
    execute = base.run
    _,sep,end = trial.DRIVER.partition('    soft = {}')
    assert sep
    trial.DRIVER = START+sep+end

    def stress(repo,job):
        base.CASES = [(f'noise/C12800US/hold{s}',s) for s in SEEDS]
        # Store only synthetic scoring inputs, never receiver events or bytes.
        src = replace_once(base.DRIVER,'    same = waves[0]==waves[1]',"""
    with open(Path(folder)/f'{a.seed}-{arm}.npz','xb') as f:
        np.savez(f,observed=pcm,templates=waves)
    same = waves[0]==waves[1]""")
        base.DRIVER = 'folder='+repr(str(folder))+'\n'+src
        compile(base.DRIVER,'stress766','exec')
        execute(repo,job)

    base.run = stress
    trial.run(repo,job,cache)


def check(log):
    pending = {(s,k) for s in SEEDS for k in ARMS}
    groups = {}
    for line in log.read_text().splitlines():
        tag,s,k,j,lag,delta,c,b,a,g,r = line.split()
        assert tag=='rival'
        pending.remove((int(s),k))
        j,c,b,a,g,r = map(int,(j,c,b,a,g,r))
        assert (j==-1 or 1536<=j<1920) and c in (0,1)
        assert min(g,r)>=0 and g+r<=1 and a-b==g-r
        assert (delta!='None' and float(delta)>0)==bool(g+r)
        if s=='7610104' and k=='aligned':
            assert (j,b,a,c)==(1768,1,0,1)
        groups.setdefault((s[:3],k),[]).append([j!=-1,b==0,a==0,b>0 and a==0,
            b==0 and a>0,g,r,c and b>0,c and a>0,c])
    assert not pending
    for label,data in groups.items():
        print(*label,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
