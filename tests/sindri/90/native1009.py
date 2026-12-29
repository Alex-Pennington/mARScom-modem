"""Check whether a 32-word native or uncapped cost list can contain truth."""
from pathlib import Path
import sys

from count941 import best, check, histogram, metric
from fresh1003 import records


def ranks(truth, values):
    v = values[:3840].tolist()
    ref = metric(truth, v)
    h = histogram(v, ref)
    top = best(v)
    first = [x for x in sorted(h)[:8] for _ in range(min(8,h[x]))][:8]
    assert first == [x for x in top if x <= ref]
    ahead = h.total()-h[ref]
    verdict = 'in' if h.total() <= 32 else 'out' if ahead >= 32 else 'tie'
    return ahead+1, h.total(), ref-top[0], verdict


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
    for key,truth,v,rows in records(Path(sys.argv[1])):
        print(key, ranks(truth,v), ranks(truth,rows.sum(axis=1)), flush=True)
