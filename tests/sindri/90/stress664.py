"""Challenge release-time mismatch counts on independent paired noise controls."""
from pathlib import Path
import sys

import release663 as study

SEEDS = [('300S',6640101),('300S',6640102),('150S',6640201),('150S',6640202)]
LEVELS = (900,9000)
ARMS = ['full','dip-full']


def run(repo,job):
    # Reuse the stock and traced builds for all arms. Distinct scratch paths
    # allow two levels on the same payload and same standardized noise draws.
    cases = [(f'noise/{mode}/hold664-{sd}',seed)
                   for mode,seed in SEEDS for sd in LEVELS]
    study.run(repo,job,levels=True,cases=cases,arms=ARMS)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
