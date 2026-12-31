# SPDX-License-Identifier: GPL-3.0-or-later
"""Check unavoidable wins even if paired-digit blends can vary between paths."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import escape604ji as e

j = e.h.g.j


def classify(leader, a, b, adverse, cap=4096):
    ref = e.cube.signs([leader])[0]

    def margin(v):
        return e.cube.lower(a, b, ref-e.cube.signs([v])[0])

    # One rival beating the leader at a paired vertex rules out a forced win.
    if leader != adverse and margin(adverse) < 0:
        return 'direct', [(adverse, margin(adverse))]
    worst = [-v for v in e.cube.favorable(leader, [-x for x in a], [-y for y in b])]
    score = sum(int(s)*x for s, x in zip(ref, worst, strict=True))
    # Integer scores. Include every tie unless the threshold is already minimal.
    if score == -sum(map(abs, worst)):
        return 'open', []
    hits, complete = e.above(worst, score-1, cap)
    if complete and (score, leader) not in hits:
        raise ValueError('original missing at its own score')
    rivals = [(v, margin(v)) for _, v in hits if v != leader]
    # Later checks use the entire challenger list, not just one counterexample.
    if not complete or any(m == 0 for _, m in rivals):
        return 'open', rivals
    if any(m < 0 for _, m in rivals):
        return 'alternative', rivals
    return 'forced', rivals


def measure(truth, choices, views, solve):
    rows = [(next(iter(group)), 1) for group in choices.values()]
    counts, _, leader = j.d.c.vote.tally(rows)
    if (list(choices) != list(range(1536)) or counts[leader] != 175
            or (leader ^ truth).bit_count() != 28):
        raise ValueError('unexpected leader')
    positions = [i for i, (v, _) in enumerate(rows) if v == leader]
    base, _, raw, full, exposed = views
    a = np.where(exposed, raw, base)[positions]
    b = np.where(exposed, full, base)[positions]
    worst = j.d.t.reach.extreme(e.cube.signs([leader])[0], a, b, False)
    adverse = solve(worst)
    if sum(w == leader for w, _ in adverse) != 2:
        raise ValueError('earlier floor changed')
    for i, (v, ties) in zip(positions, adverse, strict=True):
        if ties != 1:
            raise ValueError('ambiguous adverse winner')
        status, rivals = classify(leader, *j.endpoints(views, i), v)
        yield i, leader, status, rivals


def check(records):
    if len(records) != 175 or len({i for i, *_ in records}) != 175:
        raise ValueError('missing or duplicate path')
    if any(m == 0 for _, _, _, r in records for _, m in r):
        raise ValueError('paired equality needs separate accounting')
    extra = [(i, status, len(r), sum(m < 0 for v, m in r))
             for i, leader, status, r in records if status != 'direct']
    if extra != [(78, 'alternative', 26, 12), (279, 'alternative', 4, 2),
                 (280, 'forced', 0, 0), (1242, 'alternative', 19, 9), (1500, 'forced', 0, 0)]:
        raise ValueError('different floor')
    return extra


def report(root, truth, choices, views):
    records = list(measure(truth, choices, views, lambda data: j.d.c.vote.winners(root/'vote', data)))
    print('Floor', check(records))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        j.d.reproduce(Path(tmp), report)
