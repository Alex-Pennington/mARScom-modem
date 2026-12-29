"""Test central-sample evidence and independent noise after a synthetic fade."""
import inspect
import math
from pathlib import Path
import sys

import locate736 as old
from shift656 import replace_once

CASES = [('clean' if k % 2 else 'noise', 7370100+k) for k in range(1, 5)]


def refine(pcm, coarse):
    if coarse is None:
        return None
    scale = math.sin(math.pi/2400)

    def loss(c):
        return old.curvature(pcm, c)+(pcm[c]/scale)**2

    return min(range(coarse-16, coarse+17), key=loss)


TRIAL = """
    for rms, samples in noise.items():
        xobs = array.array('h', (clamp(v+rms*w) for v,w in zip(y,samples)))
        assert len(xobs) == len(y)
        coarse, before = locate(xobs)
        after = refine(xobs, coarse)
        def offset(t):
            return None if center is None or t is None else t-center
        print(a.seed, label, rms, center, coarse, before, after,
              offset(before), offset(after),
              None if before is None else xobs[before],
              None if center is None else xobs[center], flush=True)
"""


def run(repo, job):
    base = old.base
    cases = [('noise', 7360102), ('noise', 7360104)] + CASES
    base.CASES = [(f'{kind}/C12800US/hold{seed}', seed) for kind, seed in cases]
    source, mark, _ = old.DRIVER.partition('    coarse, refined = locate(y)')
    assert mark
    # Only the two failed conditions from 736 enter diagnosis. Never fit
    # parameters on the four new seeds. Reuse each Gaussian draw across RMS.
    source = replace_once(source, 'seen = set()', """seen = set()
diagnosis = a.seed in (7360102, 7360104)
rng = random.Random(a.seed+37000000)
draw = [rng.gauss(0,1) for _ in source]
noise = {rms:draw for rms in ([0] if diagnosis else [0,1,4])}""")
    source = replace_once(source, '    center = None', """    if diagnosis and label!='late':
        continue
    center = None""")
    base.COMPARE = ''
    helper = replace_once(inspect.getsource(refine), 'old.curvature(', 'curvature(')
    base.DRIVER = inspect.getsource(old.curvature)+inspect.getsource(old.locate)+helper+source+TRIAL
    base.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    assert refine([0]*5000, None) is None
    run(*(Path(s).resolve() for s in sys.argv[1:]))
