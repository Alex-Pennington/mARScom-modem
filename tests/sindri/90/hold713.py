"""Hold the local fit and longer residual cutoff fixed on new data."""
from pathlib import Path
import sys
import numpy as np
import residual712
from check671 import collect
from check712 import scores
from refit712 import run as refit

CASES = [('clean' if k % 2 else 'noise', 7130100+k) for k in range(1, 5)]
LABELS = ('full', 'low', 'short', '90', '85', '75', '65')


def check(repo, path):
    rows = collect(path.read_text().splitlines(), CASES, LABELS)
    total = np.zeros((2, 2), dtype=int)
    for e in rows:
        assert e['ok'] and e['clean'] and not e['sign_errors'] and not any(e['erased'])
        value = scores(e['samples'])[0][1]
        total[int(not e['exact'])] += [1, value >= .36988068]
    print('total, flagged by exact then wrong', total.tolist())
    refit(repo, path)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1] == '--check':
        check(*map(Path, sys.argv[2:]))
    else:
        residual712.CASES, residual712.LABELS = CASES, LABELS
        residual712.run(*(Path(s).resolve() for s in sys.argv[1:]))
