# SPDX-License-Identifier: GPL-3.0-or-later
"""Convex mixing of *post*-rescore metrics. Only retrospective access is tested."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import depth604im as depth
from list514 import outputs


def signs(words):
    # Undo the six-bit rotation. Soft values are already deinterleaved.
    bits = np.asarray(words, dtype=np.int64)[:, None] >> np.arange(39, -1, -1) & 1
    bits = np.roll(bits, -6, axis=1)
    reg = sum(np.roll(bits, k, axis=1) << k for k in range(7))
    return 1-2*np.stack(outputs(reg), axis=-1).reshape(len(words), 80)


def rivals(truth, native):
    local = {truth ^ sum(1 << i for i in js)
             for n in (1, 2) for js in combinations(range(40), n)}
    return sorted((local | set(native)) - {truth})


def records(seed, out, log):
    original = '\n'.join(s for s in log.splitlines() if not s.startswith('Soft '))
    depth.ib.assess(seed, out, original)
    rows = [s.split() for s in log.splitlines() if s.startswith(('Soft ', 'View '))]
    if {int(v[1]) for v in rows} != set(depth.ib.EXPECTED[seed]):
        raise ValueError('unexpected observations')
    for word in depth.ib.EXPECTED[seed]:
        payload = bytes.fromhex(out.splitlines()[0])[5*word:5*word+5]
        if len(payload) != 5:
            raise ValueError('incomplete payload')
        truth = int.from_bytes(payload, 'big')
        obs = list(depth.observations([s for s in rows if int(s[1]) == word], word))
        pool = rivals(truth, (winner for winner, _ in obs))
        delta = signs(pool)-signs([truth])
        for k in (0, 1):
            winners, values = zip(*obs[k::2])
            soft = np.asarray(values)
            if not np.all(np.isfinite(soft)):
                raise ValueError('nonfinite scores')
            yield word, k, truth, pool, delta, winners, soft


def groups(gap):
    """Screen in floating point. No numerical claim until verify() succeeds."""
    # gap[r,j] is the rival-minus-truth score on training path j.
    used = gap.min(axis=1) > 0
    singles = np.flatnonzero(used).tolist()
    pairs = []
    for i in np.argsort(-gap.min(axis=1), kind='stable'):
        if used[i]:
            continue
        # A partner must reverse the deficit at the weakest path.
        k = gap[i].argmin()
        options = np.flatnonzero((~used) & (gap[:, k]+gap[i, k] > 0))
        if not len(options):
            continue
        worst = (gap[options]+gap[i]).min(axis=1)
        if worst.max() > 0:
            j = options[worst.argmax()]
            used[[i, j]] = True
            pairs.append((int(i), int(j)))
    return singles, pairs


def verify(delta, soft, singles, pairs):
    """Prove each strict bound using only integer products, no LP tolerance."""
    ids = singles + [i for pair in pairs for i in pair]
    if (len(ids) != len(set(ids)) or any(not 0 <= i < len(delta) for i in ids)
            or any(len(pair) != 2 for pair in pairs)):
        raise ValueError('reused or invalid rival')
    if not ids or any(not np.any(d) for d in delta[ids]):
        raise ValueError('empty certificate or truth as rival')
    # A different common denominator on each path preserves the sign.
    exact = np.asarray([depth.integers(row) for row in soft], dtype=object)
    checks = [delta[i] for i in singles] + [delta[i]+delta[j] for i, j in pairs]
    for row in checks:
        at = np.flatnonzero(row)
        if not len(at) or min(exact[:, at] @ row[at].astype(object)) <= 0:
            raise ValueError('weak, tied or reversed certificate')
    return len(checks)


def count_singles(delta, soft, gap, singles):
    # Every other rival has at least one nonpositive gap.
    mask = np.ones(len(delta), bool)
    mask[singles] = False
    idx = np.flatnonzero(mask)
    for i, k in zip(idx, gap[idx].argmin(axis=1)):
        if sum(int(a)*b for a, b in zip(delta[i], depth.integers(soft[k]))) > 0:
            raise ValueError('uncertain rejection')


def nearby(words, pool, truth, soft):
    # Exploratory extension outside the original candidate pool.
    extra = sorted(set().union(*(rivals(w, []) for w in words)) - set(pool) - {truth})
    for j in range(0, len(extra), 512):
        delta = signs(extra[j:j+512])-signs([truth])
        count_singles(delta, soft, delta @ soft.T, [])
    return len(extra)


EXPECTED = {(40126412, 8): (1383, 0, 1), (40126433, 2): (918, 1038, 1068),
            (40126433, 5): (1294, 82, 46), (4803671, 6): (886, 1076, 1129),
            (4909157, 3): (923, 369, 858)}


def closest(truth, winners, soft, log):
    # Compare true scores across paths, not numerators at different scales.
    training = [int(v.split()[3], 16) for v in log.splitlines() if v.startswith('View 8 ')]
    if len(training) != 1536 or min((x ^ truth).bit_count() for x in training) != 10:
        raise ValueError('unexpected training distance')
    delta = signs(winners)-signs([truth])
    scores = [sum(int(a)*Fraction(float(b)) for a, b in zip(d, x) if a)
              for d, x in zip(delta, soft, strict=True)]
    i = scores.index(min(scores))
    if (i//24, i%24+1, (winners[i] ^ truth).bit_count()) != (40, 15, 21):
        raise ValueError('closest compensated path changed')
    if not 205.628628 < scores[i] < 205.628630:
        raise ValueError('unexpected deficit')
    print('Minimum deficit', float(scores[i]))


def report(exe, seed, out, log):
    for word, view, truth, pool, delta, winners, soft in records(seed, out, log):
        expected = EXPECTED[seed, word]
        if (len(pool) != expected[0] or len(pool) != len(set(pool)) or truth in pool
                or winners.count(truth) != expected[view+1]):
            raise ValueError('changed rival or control set')
        if truth in winners:
            # A single path where truth wins disproves universal exclusion.
            k = winners.index(truth)
            if depth.rank(exe, [(truth, truth, soft[k])]) != [(0, 1)]:
                raise ValueError('ambiguous control')
            print('Control', seed, word, view, len(pool), winners.count(truth))
            continue
        if (seed, word, view) != (40126412, 8, 0):
            raise ValueError('missing control')
        closest(truth, winners, soft, log)
        gap = delta @ soft.T
        singles, pairs = groups(gap)
        bound = verify(delta, soft, singles, pairs)
        count_singles(delta, soft, gap, singles)
        universal = [pool[i] for i in singles]
        distances = sorted((truth ^ w).bit_count() for w in universal)
        if (distances != [12, 20, 21, 21, 21, 23, 26] or bound < 29
                or not set(universal).issubset(winners)):
            raise ValueError('different exclusion evidence')
        extra = nearby(universal, pool, truth, soft)
        if extra != 5656:
            raise ValueError('different extension')
        print('Excluded', seed, word, view, len(pool), len(singles), len(pairs),
              'rank at least', bound+1, 'extra checked', extra)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        depth.build(d/'trace')
        depth.compile_audit(d/'ranks')
        seen = {}
        for args in depth.ib.inputs():
            s = int(args[0])
            if s in depth.SEEDS:
                if s in seen:
                    raise ValueError('duplicate signal')
                out, log, seen[s] = depth.ib.hy.paired(d/'trace', args, d/'wave')
                report(d/'ranks', s, out, log)
        if set(seen) != set(depth.SEEDS) or len(set(seen.values())) != len(seen):
            raise ValueError('incomplete or repeated signals')
