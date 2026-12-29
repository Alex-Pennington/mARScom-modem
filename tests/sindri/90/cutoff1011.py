"""Exact multiplicity of the third terminal path cost. No waveform rendering."""
from pathlib import Path
import sys

from count941 import best, check, histogram, metric
from fresh1003 import records


def run(cache):
    check()
    for key,truth,v,_ in records(cache):
        soft = v[:3840].tolist()
        top = best(soft)
        cutoff = top[2]
        h = histogram(soft, cutoff)
        count = h.total()
        ahead = count-h[cutoff]
        assert ahead < 3 <= count and (count > 3) == (top[3] == cutoff)
        prefix = [x for x in sorted(h)[:8] for _ in range(min(8,h[x]))][:8]
        assert prefix == [x for x in top if x <= cutoff]
        print(key,cutoff-top[0],ahead,h[cutoff],count,count <= 32,
              metric(truth,soft) <= cutoff)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
