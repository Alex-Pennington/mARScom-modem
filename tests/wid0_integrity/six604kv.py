# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 32. Classify six-path access, then test the separate high-weight slice."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import floor604ku as u

k, e, p = u.k, u.e, u.p
q, j = p.q, k.r.j
TRIPLE = (253, 547, 644, 873, 974, 1049, 1315)
CHILDREN = (313, 314, 316, 318, 321, 330, 356)
# Last witnessed 64th. The next 64th starts an excluded interval.
LIMITS = {120: 20, 171: 20, 314: 31}


def project(sevens, sets):
    # u.prepare has already scored the simultaneous 748, 1448, 280 loss.
    if (sevens[125] != TRIPLE or tuple(sets[i] for i in CHILDREN) !=
            tuple(sorted(combinations(TRIPLE, 6)))):
        raise ValueError('changed triple or child')
    if not set(combinations(k.PARENT, 6)) <= set(sets):
        raise ValueError('missing double-loss child')


def classify(data, truth, cuts, sevens, solve, score):
    before = list(k.b.survivors(p.k.PATHS, cuts, 6))
    groups = sorted(a for a in before if len(a) == 6)
    inherited = {x for a in sevens for x in combinations(a, 6)}
    if (len(groups) != 444 or len(set(groups)) != 444 or len(inherited) != 348
            or not inherited <= set(groups) or set(sevens) != {a for a in before if len(a) == 7}
            or e.km.membership(sevens) != e.km.UPPER[7]):
        raise ValueError('different initial coverage')
    extra, scores, direct = e.old.partition(data, truth, groups, inherited, solve, score,
                                            endpoints=p.ends)
    sets = sorted(inherited | set(scores))
    final = cuts + extra
    left = list(k.b.survivors(p.k.PATHS, final, 5))
    e.km.check_survivors(before, left, sets)
    if (len(scores) != 10 or direct != 49 or len(extra) != 52
            or e.km.membership(sets) != e.km.PRIOR
            or Counter(map(len, left)) != {5: 649, 6: 358, 7: 130, 8: 26, 9: 2}
            or any(n != 6 or not n <= original <= high for n, original, high, _ in scores.values())
            or sets[237] not in scores or set(scores[sets[237]][3]) != {280, 819, 1052}):
        raise ValueError('changed membership, tally or reserve losses')
    project(sevens, sets)
    print('Six-path controls', [(sets.index(a), s) for a, s in scores.items()])
    return sets, final


def missing(words, rows, gaps, confirm):
    """Replay all inherited exclusions on their actual six-path subsets."""
    proofs = defaultdict(list)
    for (a, i, v), tag, z in rows:
        if i != 1448 or tag not in ('excluded', 'reused'):
            raise ValueError('invalid parent proof')
        proofs[v].append(({path for _, path, _, _ in z if path != i}, z))
    pending = []
    for a in combinations(k.PARENT, 6):
        for v in words:
            proof = next((z for support, z in proofs[v] if support.issubset(a)), None)
            if proof is None:
                pending.append((a, v))
            else:
                confirm(a, v, proof)
    if (len(words) != 96 or len(set(words)) != 96 or pending != gaps
            or len(pending) != 334 or len({a for a, _ in pending}) != 13):
        raise ValueError('changed restricted coverage')
    return pending


def screen(data, truth, choices, leader, rows, pending, ends):
    hints = e.shortlist(choices, truth, list(combinations(k.PARENT, 7)), rows)
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})
    full = {i: q.build(data, i, truth, pool, ends) for i in k.PARENT}
    small = {i: q.build(data, i, truth, sorted(hints[i]), ends) if hints[i] else full[i]
             for i in k.PARENT}
    known = defaultdict(list)
    for ids, v in pending:
        extra = q.build(data, 1448, v, [leader], ends)
        z = next((w for support, w in known[v] if support.issubset(ids)), None)
        tag = 'reused'
        if z is None:
            tag, z = q.strict(data, [small[i] for i in ids]+[extra], truth, (),
                              limit=1, endpoints=ends)
            if tag != 'excluded':
                tag, z = q.strict(data, [full[i] for i in ids]+[extra], truth, ids, endpoints=ends)
            if tag == 'excluded':
                known[v].append(({i for _, i, _, _ in z if i != 1448}, z))
        yield (ids, v), tag, z


def margin(v, leader, soft):
    # Soft values are in trellis order. Invert the transmitted permutation.
    if len(soft) != 80:
        raise ValueError('incomplete path')
    x, y = q.wire(v), q.wire(leader)
    return sum((x[i]-y[i])*soft[51*i % 80] for i in range(80))


def displaced(data, leader, a, v, ends, z, score):
    # Recheck the particular word, even if a third word actually wins.
    soft = q.cube.combine(*ends(data, 1448), z)
    if margin(v, leader, soft) <= 0:
        raise ValueError('challenger did not beat original')
    actual, original, high, lost = score(ends, z)
    if actual != a or not 6 <= original <= high or set(lost) != {748, 1448}:
        raise ValueError('different joint displacement')
    return original, high


def check_gaps(sets, words, pending, results, confirm, rank):
    controls, counts = {}, Counter()
    for expected, (key, tag, z) in zip(pending, results, strict=True):
        if expected != key:
            raise ValueError('wrong challenge')
        a, v = key
        if tag in ('reused', 'excluded'):
            confirm(a, v, z)
        elif tag == 'witness' and v == words[35] and z[24] == 0:
            controls[sets.index(a)] = rank(a, v, z)
        else:
            raise ValueError('unsettled condition')
        counts[tag] += 1
    if set(controls) != set(LIMITS) or counts['witness'] != 3:
        raise ValueError('different witness set')
    print('Quarter', counts, controls)


def bracket(data, truth, leader, sets, v, solve, score):
    for n, lo in LIMITS.items():
        a = sets[n]
        low, high, fixed = k.r.band(lo, 64, 64), k.r.band(lo+1, 64, 64), k.r.band(lo+1, lo+1, 64)
        tag, z = solve(a, low, v)
        if tag != 'witness' or z[24] != 0:
            raise ValueError('missing lower endpoint')
        result = displaced(data, leader, a, v, low, z, score)
        tag, proof = solve(a, high, v)
        if tag != 'excluded':
            raise ValueError('missing upper exclusion')
        q.confirm(data, truth, a, v, leader, proof, high, 1448)
        # Non-vacuity at the upper boundary. Additional correct paths are allowed.
        tag, weights = solve(a, fixed, None)
        if tag != 'witness':
            raise ValueError('no upper control')
        actual, original, top, lost = score(fixed, weights)
        if not set(a) <= set(actual) or 1448 in lost or not len(actual) <= original <= top:
            raise ValueError('contradictory upper control')
        extra = tuple(sorted(set(actual) - set(a)))
        if extra != ((1315,) if n == 120 else ()):
            raise ValueError('different extra correct paths')
        print('Group', n, lo, result, lo+1, len(actual), original, top, lost, 'extra', extra)


def restricted(data, truth, choices, leader, sets, words, rows, gaps, score):
    ends = k.r.band(1, 4, 4)

    def confirm(a, v, z):
        q.confirm(data, truth, a, v, leader, z, ends, 1448)

    pending = missing(words, rows, gaps, confirm)
    results = screen(data, truth, choices, leader, rows, pending, ends)
    check_gaps(sets, words, pending, results, confirm,
               lambda a, v, z: displaced(data, leader, a, v, ends, z, score))
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})

    def solve(a, band, v):
        terms = [q.build(data, i, truth, pool, band) for i in a]
        if v is not None:
            terms.append(q.build(data, 1448, v, [leader], band))
        return q.strict(data, terms, truth, a, endpoints=band)

    bracket(data, truth, leader, sets, words[35], solve, score)


def prepare(root, truth, choices, views):
    upper = []
    data, cuts, solve, leader, previous, sevens = u.prepare(
        root, truth, choices, views, projection_check=lambda *args: upper.append(args))

    def score(a, z):
        return j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank', endpoints=p.ends)

    def rank(ends, z):
        return j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                            watched=j.WATCH+(1052,), endpoints=ends)

    sets, final = classify(data, truth, cuts, sevens, solve, score)
    record, = upper
    restricted(data, truth, choices, leader, sets, *record, rank)
    # No restricted proof enters the unrestricted history or cuts.
    return data, final, solve, leader, previous, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
