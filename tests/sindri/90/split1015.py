"""Separate strict, tied and mixed rivals around a pinned payload interval."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

from closed1013 import closed, encode, records


def split(values, lo, end, state_lock):
    # The entering XOR state is zero iff the previous six input bits are zero.
    n = len(values)//2
    assert 6 <= lo and lo+6 <= end <= n
    fixed = set(range(lo-6 if state_lock else lo, end))
    both = closed(values, fixed)
    left = closed(values, fixed | set(range(end, n)))
    right = closed(values, fixed | set(range(lo)))
    base = Counter({0: 1})
    mixed = both.copy()
    mixed.subtract(left)
    mixed.subtract(right)
    mixed.update(base)
    assert min(mixed.values()) >= 0
    result = [left-base, right-base, +mixed]
    assert sum(result, base) == both
    # Six forced symbols flush all incoming differences by end.
    assert right == closed(values[2*end:])
    if state_lock:
        assert left == closed(values[:2*lo])
    return result


def check():
    for v in ([0]*44, [4, -5, -6, 1]*11, list(range(-22, 22))):
        for lock in (False, True):
            expected = [Counter() for _ in range(3)]
            for b in product((0, 1), repeat=10):
                if not any(b) or (lock and any(b[2:8])):
                    continue
                code = encode(b[:8]+(0,)*6+b[8:]+(0,)*6)
                delta = sum(x*y for x, y in zip(code, v, strict=True))
                if delta <= 0:
                    i = int(any(b[:8]))+2*int(any(b[8:]))-1
                    expected[i][delta] += 1
            assert split(v, 8, 14, lock) == expected


def run(cache):
    check()
    for key, truth, v, _ in records(cache):
        values = (v[:3840]*[2*(1-2*b) for b in encode(truth)])[1260:1440].tolist()
        # Additional localization, fixing a suffix of the incoming state.
        ranks = []
        for k in range(7):
            h = closed(values, range(27-k, 48))
            ranks.append((1+h.total()-h[0], h.total()))
        print(key, '0..6 preceding bits', ranks)
        for name, mask in [('655', {25}), ('655+center', {25} | set(range(27, 48)))]:
            h = closed(values, mask)
            print(key, name, 1+h.total()-h[0], h.total(), min(h))
        for lock in (False, True):
            parts = split(values, 27, 48, lock)
            total = sum(parts, Counter())
            first = 1+total.total()-total[0]
            last = 1+total.total()
            assert ranks[6 if lock else 0] == (first, last)
            print(key, lock, [(h.total()-h[0], h[0], min(h, default=None)) for h in parts],
                  'rank', first, last, 'top32', last <= 32)
            if key == '10030101-noise' and not lock:
                assert (first, last) == (97, 101)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
