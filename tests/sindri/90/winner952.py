"""Copy differences of current winning codewords. Never choose sites using truth."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cross949 import ERRORS, build, read, replay
from metric916 import encode
from prefix918 import EDGES


def trace(v):
    paths = [(0, 0)] + [None]*63
    outputs, winners = [], []
    for j in range(1920+34):
        u, w = v[2*j:2*j+2]
        nxt = [None]*64
        for s, b, t, x, y in EDGES:
            if paths[s] is None:
                continue
            d, word = paths[s]
            d += 2*(x*u+y*w)
            if nxt[t] is None or d < nxt[t][0]:
                nxt[t] = d, word | (b << j)
        paths = nxt
        if j >= 34:
            _, best = min(paths, key=lambda p: p[0])
            winners.append(best)
            outputs.append((best >> (j-34)) & 1)
    return outputs, winners


def code(word, idx):
    return list(encode((word >> j) & 1 for j in range(idx+35)))


def follow(src, dst):
    target, winners = trace(src)
    rows, bits, steps, sites = [src], [target], [], set()
    mixed = list(dst)
    for iteration in range(17):
        actual, current = trace(mixed)
        rows.append(mixed.copy())
        bits.append(actual)
        if actual == target or iteration == 16:
            break
        idx = next(j for j in range(1920) if actual[j] != target[j])
        x, y = code(winners[idx], idx), code(current[idx], idx)
        add = {j for j, (a, b) in enumerate(zip(x, y, strict=True))
               if a != b and src[j] != mixed[j]}
        assert add and not sites & add
        steps.append((idx, len(add)))
        sites.update(add)
        for j in add:
            mixed[j] = src[j]
    return rows, bits, steps, sites


def audit(exe, truth, src, dst):
    rows, bits, steps, sites = follow(src, dst)
    expected = [sorted(j ^ 7 for j, x in enumerate(row) if x != truth[j]) for row in bits]
    assert expected == replay(exe, truth, rows)
    outside = sorted(j for j in sites if not 1260 <= j < 1440)
    print(steps, len(sites), outside, [len(e) for e in expected], bits[-1] == bits[0], flush=True)
    return sites


def run(exe, folder):
    for seed in ERRORS:
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert ref == truth
        print(seed)
        f = audit(exe, truth, delay, base)
        r = audit(exe, truth, base, delay)
        print('overlap', len(f & r), 'union', len(f | r))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
