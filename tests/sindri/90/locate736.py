"""Blind integer center estimates on new synthetic 48 kHz draws. No decoding."""
import inspect
import math
from pathlib import Path
import sys

import soft671 as base

CASES = [('clean' if k % 2 else 'noise', 7360100+k) for k in range(1, 5)]


def curvature(pcm, center):
    # Test a local cusp. Use a second difference to penalize sharp jumps.
    x = [pcm[center+i]/math.sin(math.pi*abs(i)/2400) if i else 0
         for i in range(-8, 9)]
    x[8] = (x[7]+x[9])/2
    return sum((l-2*m+r)**2 for l, m, r in zip(x, x[1:], x[2:]))


def locate(pcm):
    energy = [0]
    for v in pcm:
        energy.append(energy[-1]+v*v)
    peak = max((b-a for a, b in zip(energy, energy[720:])), default=0)
    if not peak:
        return None, None
    candidates = []
    for k in range(1200, len(pcm)-1200+1):
        flank = min(energy[k-480]-energy[k-1200], energy[k+1200]-energy[k+480])
        if 20*flank < peak:
            continue
        valley = energy[k+16]-energy[k-16]
        ratio = 720*valley/(32*flank)
        if ratio < .0025:
            candidates.append((ratio, k))
    if not candidates:
        return None, None
    _, coarse = min(candidates)
    refined = min(range(coarse-16, coarse+17), key=lambda c: curvature(pcm, c))
    return coarse, refined


DRIVER = """
fs,x = transmit(a.truth,False)
assert fs == 48000 and len(a.truth)==240
source = channel(x,fs)
turn,_,_ = positions(a,len(x))
assert turn == 18316
seen = set()
for label in ['full','low','short','30','early','center','late']:
    center = None
    y = source[:]
    if label == 'low':
        y = array.array('h',(clamp(v/4) for v in source))
    elif label == 'short':
        fs, short = transmit(a.truth[:120],False)
        assert fs == 48000
        y = channel(short,fs)
    elif label != 'full':
        start = turn+{'early':-400,'late':400}.get(label,0)
        floor = .30 if label=='30' else 0
        for j in range(2400):
            y[start+j] = clamp(source[start+j]*(floor+(1-floor)*abs(math.cos(math.pi*j/2400))))
        if floor == 0:
            center = start+1200
    digest = sha(y.tobytes())
    assert digest not in seen
    seen.add(digest)
    coarse, refined = locate(y)
    print(a.seed, label, center, coarse, refined,
          None if center is None or refined is None else refined-center, flush=True)
"""


def run(repo, job):
    base.CASES = [(f'{kind}/C12800US/hold{seed}', seed) for kind, seed in CASES]
    base.COMPARE = ''
    base.DRIVER = inspect.getsource(curvature)+inspect.getsource(locate)+DRIVER
    base.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    assert locate([0]*5000) == (None, None)
    assert locate([20]*5000) == (None, None)
    run(*(Path(s).resolve() for s in sys.argv[1:]))
