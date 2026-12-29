"""Constrain one payload bit and audit the resulting path margins."""
from collections import Counter
from pathlib import Path
import sys

from classes947 import ERRORS, partition, read
from count941 import best, metric
from prefix918 import EDGES
from support929 import observe
from metric916 import encode


def constrained(v, index, value):
    paths = [(0, 0)] + [None]*63
    result = {}
    for j in range(1920):
        nxt = [None]*64
        u, w = v[2*j:2*j+2]
        for s, b, t, a, c in EDGES:
            if paths[s] is None or (j == index and b != value):
                continue
            d, word = paths[s]
            d += 2*(u*a+w*c)
            if nxt[t] is None or d < nxt[t][0]:
                nxt[t] = (d, word | b << j)
        paths = nxt
        if j in (index+34, 1919):
            d, word = min((p for p in paths if p is not None), key=lambda p: p[0])
            bits = [(word >> i) & 1 for i in range(j+1)]
            assert bits[index] == value and metric(bits, v[:2*j+2]) == d
            result[j] = d, list(encode(bits))
    return result


def audit(v, truth, idx, groups):
    good = constrained(v, idx, truth[idx])
    bad = constrained(v, idx, 1-truth[idx])
    emitted, final, _ = observe(v, 1920)
    for step, path in ((idx+34, emitted), (1919, final)):
        right, x = good[step]
        wrong, y = bad[step]
        assert min(right, wrong) == best(v[:len(x)])[0]
        by = Counter()
        for i, (a, b) in enumerate(zip(x, y, strict=True)):
            if a != b:
                group = next((k for k, mask in groups.items() if i in mask), 'other')
                by[group] += 2*v[i]*(b-a)
        assert by.total() == wrong-right
        if right != wrong:
            assert (path[idx] != truth[idx]) == (wrong < right)
        print(step, wrong-right, [by[g] for g in ('F', 'M', 'other')], int(path[idx]!=truth[idx]))


def run(folder):
    for seed, idx in zip(ERRORS, (643, 645), strict=True):
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert truth == ref
        groups = partition(base, delay)
        assert not groups['Z']
        mag = list(base)
        for i in range(1260, 1440):
            assert base[i] and delay[i]
            mag[i] = abs(delay[i]) * (1 if base[i] > 0 else -1)
        for label, v in [('base', base), ('delay', delay), ('magnitude', mag)]:
            print(seed, idx, label)
            audit(v, truth, idx, groups)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
