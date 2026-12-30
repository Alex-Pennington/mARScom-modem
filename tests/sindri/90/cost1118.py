# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the forced 699 optimum with both incoming 700 paths for 655."""
from survive1115 import sys, Path, inputs, forced, path_cost, minima
from competitor1101 import split


def breakdown(v, t):
    bit = 1-((t >> 655) & 1)
    prior, old = minima(v[:1400], 655, bit)
    now, paths = minima(v[:1402], 655, bit)
    ref = list(forced(v[:1402], 655))
    assert (prior, now) == tuple(row[bit] for row in ref[-2:])
    extensions = [(path_cost(v, p | (x << 700), 700), p | (x << 700))
                  for p in old for x in (0, 1)]
    best = min(q for q, p in extensions)
    compare = []
    for q, p in extensions:
        if q != best:
            continue
        for new in paths:
            penalty = path_cost(v, new, 699)-prior
            contributions = [(j, d) for j, d in split(v[:1402], p, new) if j >= 1400]
            assert sum(d for j, d in contributions)-penalty == best-now >= 0
            compare.append((penalty, contributions))
    return len(old), len(paths), best-now, compare


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, site, v, t in inputs(Path(sys.argv[1])):
        print(seed, site, *breakdown(v, t), flush=True)
