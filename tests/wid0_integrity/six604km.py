# SPDX-License-Identifier: GPL-3.0-or-later
"""Classify release-31 six-path groups independently of rival vote protection."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import seven604kl as seven

e, b, h = seven.e, seven.b, seven.h
# membership(sets) on the return value of six604kf.prepare(...)[-1].
PRIOR = '818493206bb30a174376632a0eda44ce1977c2acf76361ac6a7e9a83fc9d6892'


# The complete earlier seven- and eight-path lists from 604ke and 604kd.
UPPER = {
    7: 'cb0c676f19053ba060288f511bc46b9888b2d64a545a72b502cc5d77e027824a',
    8: '7f63e694511888e465ceedc79629ff67d123dba103978ee22570957f9554ac40',
}


def membership(groups):
    encoded = json.dumps(sorted(groups), separators=(',', ':')).encode('ascii')
    return sha256(encoded).hexdigest()


def check_survivors(before, remaining, accepted):
    expected = {a for a in before if len(a) > 6} | set(accepted)
    kept = [a for a in remaining if len(a) >= 6]
    if len(kept) != len(expected) or set(kept) != expected:
        raise ValueError('changed group membership')


def classify(data, truth, cuts, sevens, solve, score):
    paths = h.k.PATHS
    before = list(b.survivors(paths, cuts, 6))
    groups = sorted(a for a in before if len(a) == 6)
    inherited = {a for old in sevens for a in combinations(old, 6)}
    if (len(groups) != 446 or len(set(groups)) != 446 or len(inherited) != 348
            or len(sevens) != 130 or set(sevens) != {a for a in before if len(a) == 7}
            or not inherited <= set(groups)):
        raise ValueError('different initial sets')
    extra, scores, direct = e.partition(data, truth, groups, inherited, solve, score)
    final = cuts + extra
    sets = sorted(inherited | set(scores))
    remaining = list(b.survivors(paths, final, 5))
    check_survivors(before, remaining, sets)
    if (direct != 44 or len(extra) != 45 or len(scores) != 10
            or Counter(map(len, remaining)) != {5: 652, 6: 358, 7: 130, 8: 26, 9: 2}
            or membership(sets) != PRIOR
            or any(n != 6 or not 6 < first <= high for n, first, high, _ in scores.values())):
        raise ValueError('different six-vote census, prior membership or control')
    if any(membership(a for a in remaining if len(a) == n) != digest
           for n, digest in UPPER.items()):
        raise ValueError('changed prior upper groups')
    if sets[237] not in scores or not {280, 819, 1052} <= set(scores[sets[237]][3]):
        raise ValueError('missing simultaneous control in group 237')
    print('Direct', direct, 'extra supports', len(extra), 'sets', len(sets),
          'controls', [(sets.index(a), s[:3]) for a, s in scores.items()])
    return sets, final


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, previous, sevens = seven.prepare(root, truth, choices, views)

    def score(a, z):
        return e.j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank')

    sets, final = classify(data, truth, cuts, sevens, solve, score)
    return data, final, solve, leader, previous, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
