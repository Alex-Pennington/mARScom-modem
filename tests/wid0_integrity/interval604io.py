# SPDX-License-Identifier: GPL-3.0-or-later
"""Check paired raw-to-compensated soft interpolation *after* the demapper."""
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import blend604in as blend
from blend604in import depth, signs


def endpoints(raw, full):
    if len(raw) != 80 or len(full) != 80:
        raise ValueError('incomplete path')
    scaled = depth.integers([*raw, *full])
    return scaled[:80], scaled[80:]


def mix(a, b, weight):
    if not 0 <= weight <= 1 or not isinstance(weight, Fraction):
        raise ValueError('expected a rational fraction')
    return [(weight.denominator-weight.numerator)*x + weight.numerator*y
            for x, y in zip(a, b, strict=True)]


def gap(delta, values):
    return sum(int(d)*v for d, v in zip(delta, values, strict=True))


def closed(values):
    """Return best exact score, one emitted maximizer and its tie count."""
    n = len(values)//2
    if n*2 != len(values) or n < 6 or not all(type(v) is int for v in values):
        raise ValueError('integer branch scores required')
    taps = [(1-2*((r & 0x6d).bit_count() % 2), 1-2*((r & 0x4f).bit_count() % 2))
            for r in range(128)]
    branches = [[a*x+b*y for a, b in taps] for x, y in zip(values[::2], values[1::2])]
    best, result, count = None, None, 0
    for start in range(64):
        layer = {start: (0, 0, 1)}
        for branch in branches:
            nxt = {}
            for q, (score, path, number) in layer.items():
                for bit in (0, 1):
                    r = 2*q+bit
                    dest = r & 63
                    value = score+branch[r]
                    if dest not in nxt or value > nxt[dest][0]:
                        nxt[dest] = value, path*2+bit, number
                    elif value == nxt[dest][0]:
                        _, p, k = nxt[dest]
                        nxt[dest] = value, p, k+number
            layer = nxt
        value, path, number = layer[start]
        if best is None or value > best:
            best, result, count = value, (start << (n-6)) | (path >> 6), number
        elif value == best:
            count += number
    return best, result, count


def boundary(a, b, truth, rival):
    """Tighten the upper endpoint until truth shares the exact maximum."""
    ref = signs([truth])[0]
    weight = Fraction(1)
    for step in range(64):
        delta = signs([rival])[0]-ref
        left, right = gap(delta, a), gap(delta, b)
        if not left < 0 < right:
            raise ValueError('expected a strict crossover')
        smaller = Fraction(-left, right-left)
        if not 0 < smaller < weight:
            raise ValueError('invalid upper bound')
        weight = smaller
        values = mix(a, b, weight)
        best, winner, count = closed(values)
        if best == gap(ref, values):
            if count < 2 or gap(delta, values):
                raise ValueError('unconfirmed tie')
            return weight, rival, count, step+1
        rival = winner
    raise ValueError('unresolved boundary')


def paired(seed, out, log):
    views = iter(blend.records(seed, out, log))
    for first in views:
        word, k, truth, pool, delta, cwin, full = first
        other = next(views, None)
        if k != 0 or other is None or other[:4] != (word, 1, truth, pool):
            raise ValueError('unpaired word or rival list')
        _, _, _, _, _, rwin, raw = other
        if (len(pool), cwin.count(truth), rwin.count(truth)) != blend.EXPECTED[seed, word]:
            raise ValueError('different endpoint evidence')
        yield word, truth, pool, delta, cwin, full, rwin, raw


def exclusions(delta, raw, full, skip):
    if raw.shape != full.shape or len(raw) != len(skip):
        raise ValueError('unaligned paths')
    # Pick a rival with positive advantage at both ends, then prove it exactly.
    ids = np.minimum(delta @ raw.T, delta @ full.T).argmax(axis=0)
    excluded = 0
    for i, j in enumerate(ids):
        if skip[i]:
            continue
        a, b = endpoints(raw[i], full[i])
        if min(gap(delta[j], a), gap(delta[j], b)) <= 0:
            raise ValueError('no confirmed single rival for this path')
        excluded += 1
    return excluded


def report(seed, out, log):
    for word, truth, pool, delta, cwin, full, rwin, raw in paired(seed, out, log):
        if (seed, word) != (40126412, 8):
            i = next(i for i, (u, v) in enumerate(zip(rwin, cwin)) if u == v == truth)
            a, b = endpoints(raw[i], full[i])
            if closed(mix(a, b, Fraction(1, 2)))[1:] != (truth, 1):
                raise ValueError('missing exact midpoint control')
            print('Half control', seed, word, i//24, i%24+1)
            continue
        i = 41*24+23
        skip = [v == truth for v in rwin]
        if not skip[i] or exclusions(delta, raw, full, skip) != 1535:
            raise ValueError('raw-only path changed')
        a, b = endpoints(raw[i], full[i])
        if closed(a)[1:] != (truth, 1) or closed(b)[1:] != (cwin[i], 1):
            raise ValueError('changed endpoint')
        weight, rival, count, steps = boundary(a, b, truth, cwin[i])
        if (count != 2 or (rival ^ truth).bit_count() != 11 or
                not Fraction(3653791, 10**9) < weight < Fraction(3653792, 10**9)):
            raise ValueError('different first tie')
        outcomes = [closed(mix(a, b, Fraction(p, 100))) for p in (1, 5, 50)]
        if (any(n != 1 for _, _, n in outcomes) or
                [v for _, v, _ in outcomes[:2]] != [rival, rival] or
                (outcomes[2][1] ^ truth).bit_count() != 28):
            raise ValueError('unexpected interpolation')
        print('Excluded 1535, tie at compensated percent', float(100*weight),
              'steps', steps, 'errors', [(v ^ truth).bit_count() for _, v, _ in outcomes])


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        depth.build(root/'trace')
        seen = {}
        for args in depth.ib.inputs():
            seed = int(args[0])
            if seed in depth.SEEDS:
                if seed in seen:
                    raise ValueError('duplicate input')
                out, log, seen[seed] = depth.ib.hy.paired(root/'trace', args, root/'wave')
                report(seed, out, log)
        if set(seen) != set(depth.SEEDS) or len(set(seen.values())) != len(seen):
            raise ValueError('incomplete or repeated signals')
