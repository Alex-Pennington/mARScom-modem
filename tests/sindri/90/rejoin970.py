"""Partition best-prefix deficits at every return to a common encoder state."""
from pathlib import Path
import sys

from count941 import best, metric
from metric916 import encode, read
from support929 import observe


def events(truth, rival):
    xor_state = 0
    start = None
    for j, (x, y) in enumerate(zip(truth, rival, strict=True)):
        if start is None and x != y:
            start = j
        xor_state = (xor_state >> 1) | ((x ^ y) << 5)
        if start is not None and not xor_state:
            yield start, j+1
            start = None
    if start is not None:
        yield start, len(truth)


def run(folder, seed, expected):
    rows = [read(folder, f'{seed}-{i}') for i in range(3)]
    truth = rows[0][0]
    assert all(bits == truth for bits, _ in rows)
    vectors = [v[:3840] for _, v in rows]
    rivals = [observe(v, 1920)[1] for _, v in rows]
    assert rivals[0] == rivals[1]
    assert list(events(rivals[0], rivals[2])) == ([(633, 706)] if seed == 9680101 else [])
    for i, rival in enumerate(rivals):
        assert metric(rival, vectors[i]) == best(vectors[i])[0]
        totals = [0, 0, 0]
        seen = 0
        for a, b in events(truth, rival):
            local = truth[:a] + rival[a:b] + truth[b:]
            diff = [2*(x-y) for x, y in zip(encode(truth), encode(local), strict=True)]
            assert not any(diff[:2*a]) and not any(diff[2*b:])
            delta = [sum(x*y for x,y in zip(diff, w, strict=True)) for w in vectors]
            assert delta[i] >= 0
            totals = [x+y for x,y in zip(totals, delta)]
            count = sum(x != y for x,y in zip(truth[a:b], rival[a:b]))
            seen += count
            print(seed, i, a, b, count, delta)
        assert seen == sum(x != y for x,y in zip(truth, rival))
        assert totals == [metric(truth, w)-metric(rival, w) for w in vectors]
        assert totals[i] == expected[i]
        print(seed, i, 'total', seen, totals)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]), 9680101, [1076, 966, 22])
    run(Path(sys.argv[1]), 9680102, [0, 0, 0])
