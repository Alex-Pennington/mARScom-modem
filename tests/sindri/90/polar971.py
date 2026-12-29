"""Account for event-cost movement with disjoint classifications of coded sites."""
from pathlib import Path
import sys

from rejoin970 import encode, metric, observe, read


def kind(u, v):
    if u == v:
        return 'same'
    if not u or not v:
        return 'zero'
    return 'flip' if u*v < 0 else 'size'


def partition(t, rival, left, right):
    groups = {k: [] for k in ('same', 'zero', 'flip', 'size')}
    for j, (a, b, u, v) in enumerate(zip(encode(t), encode(rival), left, right, strict=True)):
        if a != b:
            assert 1264 <= j < 1412
            groups[kind(u, v)].append((j, 2*(a-b)*(v-u)))
    return groups


def vectors(folder, seed):
    t, left = read(folder, f'{seed}-0')
    other, right = read(folder, f'{seed}-2')
    assert t == other
    return t, left, right


def run(folder):
    t, a, b = vectors(folder, 9680101)
    for source, bounds in ((a, (1076, -2186)), (b, (202, 22))):
        rival = observe(source, 1920)[1]
        xor = [x^y for x, y in zip(t, rival, strict=True)]
        for seed in (9680101, 9680102):
            truth, left, right = vectors(folder, seed)
            test = [x^y for x,y in zip(truth, xor, strict=True)]
            v, w = left[:3840], right[:3840]
            delta = tuple(metric(truth, u)-metric(test, u) for u in (v,w))
            if seed == 9680101:
                assert delta == bounds
            else:
                assert max(delta) < 0
                assert observe(left, 1920)[1] == observe(right, 1920)[1] == truth
            groups = partition(truth, test, v, w)
            parts = [(key, len(items), sum(z for _,z in items)) for key,items in groups.items()]
            assert sum(z for _,_,z in parts) == delta[1]-delta[0]
            print(seed, sum(xor), delta, parts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
