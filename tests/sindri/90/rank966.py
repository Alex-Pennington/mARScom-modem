"""Count exact payload ranks for distinct inputs in the five agreement pairs."""
from pathlib import Path
import sys

from agree965 import pairs
from count941 import best, check, histogram, metric


def inputs(folder):
    seen = set()
    for seed, i, j, truth, a, b, x, y in pairs(folder):
        for index, v in ((i, a), (j, b)):
            if (seed, index) not in seen:
                seen.add((seed, index))
                yield seed, index, truth, v[:3840]
    assert len(seen) == 7


def ranks(bits, v):
    ref = metric(bits, v)
    counts = histogram(v, ref)
    top = best(v)
    short = [m for m in sorted(counts)[:8] for _ in range(min(8, counts[m]))][:8]
    assert short == [m for m in top if m <= ref]
    return counts.total() - counts[ref], counts[ref], ref - min(counts)


if __name__ == '__main__':
    check()
    for seed, index, bits, v in inputs(Path(sys.argv[1])):
        lower, tied, deficit = ranks(bits, v)
        print(seed, index, lower, tied, deficit, lower + tied <= 16, flush=True)
