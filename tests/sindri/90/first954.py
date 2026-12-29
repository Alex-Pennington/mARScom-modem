"""Check first-exchange damage and independently grade a transient recovery."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from count941 import best, histogram, metric
from transfer953 import build, cases, read, replay
from winner952 import code, follow, trace
from metric916 import encode


def all_pairs(factors, clock, fresh):
    yield from cases(factors, clock, fresh)
    for seed in (9400101, 9400102):
        truth, base = read(factors, f'{seed}-base')
        ref, delay = read(factors, f'{seed}-delay')
        assert ref == truth
        yield seed, 'delay', truth, base, delay


def initial(base, src):
    a, x = trace(base)
    b, y = trace(src)
    idx = next((i for i in range(1920) if a[i] != b[i]), None)
    if idx is None:
        return set(), base, src
    # Independently derive disagreements from parity of the XOR input.
    mask = {i for i, bit in enumerate(encode(((x[idx]^y[idx]) >> j) & 1
                                             for j in range(idx+35)))
            if bit and base[i] != src[i]}
    assert mask == {i for i, (r, s) in enumerate(zip(code(x[idx], idx), code(y[idx], idx)))
                    if r != s and base[i] != src[i]}
    return (mask, [b if i in mask else a for i, (a, b) in enumerate(zip(base, src))],
            [a if i in mask else b for i, (a, b) in enumerate(zip(base, src))])


def run(exe, *folders):
    for seed, label, truth, base, src in all_pairs(*folders):
        mask, f, r = initial(base, src)
        counts = list(map(len, replay(exe, truth, [base, f, src, r])))
        print(seed, label, len(mask), counts)
        if seed == 9240101 and label == 'clock':
            assert len(mask) == 22 and counts[1] == 0 and trace(f)[0] == truth
            ref = metric(truth, f[:3840])
            h = histogram(f[:3840], ref)
            top = best(f[:3840])
            assert min(h) == top[0]
            print('rank', h.total()-h[ref]+1, h.total(), [c-ref for c in top])
        if seed == 9400102 and label == 'clock':
            rows, bits, steps, sites = follow(src, base)
            assert len(steps) == 16 and len(sites) == 101 and bits[-1] != bits[0]
            more, states, extra, added = follow(src, rows[-1])
            assert not sites & added and all(1260 <= j < 1440 for j in added)
            assert states[-1] == states[0]
            assert replay(exe, truth, more) == [
                sorted(j ^ 7 for j, x in enumerate(word) if x != truth[j]) for word in states]
            print('continuation', extra, len(sites | added))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path, sys.argv[2:]))
