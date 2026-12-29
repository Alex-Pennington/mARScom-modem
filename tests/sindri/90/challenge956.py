"""Challenge highest-gap full prefixes on unused pairs from three timing sets."""
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first954 import best, build, initial, metric, read, replay
from support929 import observe


def candidate(v):
    emitted, final, _ = observe(v, 1920)
    a, b = best(v[:3840])[:2]
    assert metric(final, v[:3840]) == a
    return emitted, final, b-a


def compare(exe, truth, left, right):
    mask, f, r = initial(left, right)
    rows = [left, right, f, r] if mask else [left, right]
    data = [candidate(v) for v in rows]
    gaps = [d[2] for d in data]
    winners = [j for j, g in enumerate(gaps) if g == max(gaps)]
    if not mask:
        assert data[0][0] == data[1][0]
        options = [data[0][0]]
        winners = []
    else:
        options = [d[1] for d in data]
    selected = {tuple(options[j]) for j in (winners or [0])}
    native = replay(exe, truth, rows)
    assert native == [sorted(i ^ 7 for i, x in enumerate(e) if x != truth[i]) for e, _, _ in data]
    errors = lambda word: sum(a != b for a, b in zip(truth, word, strict=True))
    print(list(map(len, native[:2])), gaps, list(map(errors, options)), winners,
          sorted(map(errors, selected)), flush=True)


def run(exe, factors, clock):
    for seed in (9240101, 9400101, 9400102):
        pairs = {k: read(factors, f'{seed}-{k}') for k in ('delay', 'clock')}
        pairs['joint'] = read(clock, f'{seed}-noise')
        for a, b in combinations(pairs, 2):
            truth, left = pairs[a]
            other, right = pairs[b]
            assert truth == other
            print(seed, a, b, end=' ')
            compare(exe, truth, left, right)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path, sys.argv[2:]))
