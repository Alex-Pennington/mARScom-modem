# SPDX-License-Identifier: GPL-3.0-or-later
"""Close the lower tallies at release 30 with disjoint replacement votes."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import six604kf as six
import small604jr as small

b, g, k = six.b, six.g, six.k
WATCH = (366, 1500, 279, 288, 845)
# Upper sets, single conditions, possible losses, affected sets, joint conditions.
EXPECTED = {2: (183, 1098, 66, 29, 638), 3: (526, 7364, 75, 43, 1494),
            4: (764, 19100, 62, 44, 1830), 5: (647, 32350, 23, 15, 1089)}
DEFAULT = {2: 279, 3: 288, 4: 845, 5: 1052}
# Each spare covers (lexicographic set index, watched path, challenger index).
# Only the assignment is fixed. All words and exclusions are recomputed.
SPECIAL = {
    2: {
        288: [(107, 1500, 2), (107, 1500, 3), (107, 1500, 4), (138, 1500, 2), (138, 1500, 3),
              (138, 1500, 4), (140, 1500, 2), (140, 1500, 3), (140, 1500, 4), (165, 1500, 3),
              (165, 1500, 4), (169, 1500, 2), (169, 1500, 3), (169, 1500, 4)],
        845: [(111, 366, 0), (113, 366, 0), (116, 366, 0), (176, 366, 0)],
    },
    3: {
        819: [(200, 1500, 3)],
        1052: [(411, 1500, 2), (411, 1500, 3), (411, 1500, 4), (413, 1500, 2),
               (413, 1500, 3), (413, 1500, 4), (431, 1500, 2), (431, 1500, 3),
               (431, 1500, 4)],
        904: [(428, 1500, 3), (487, 1500, 3), (518, 1500, 3)],
        845: [(428, 1500, 4), (433, 366, 0), (487, 1500, 4), (518, 1500, 4)],
        296: [(433, 1500, 3)],
    },
    4: {
        748: [(286, 288, 9), (288, 288, 1), (288, 288, 4), (288, 288, 9), (293, 288, 1),
              (295, 288, 9), (388, 288, 4), (546, 288, 1)],
        1448: [(379, 288, 9)],
        1052: [(426, 1500, 4), (431, 1500, 3), (431, 1500, 4), (445, 1500, 3),
               (445, 1500, 4), (486, 1500, 4), (705, 1500, 3), (705, 1500, 4),
               (707, 1500, 2), (707, 1500, 3), (707, 1500, 4), (718, 1500, 3),
               (718, 1500, 4)],
        819: [(428, 1500, 3), (497, 1500, 3), (702, 1500, 4)],
        904: [(702, 1500, 3), (759, 1500, 3)],
    },
    5: {
        1448: [(166, 1500, 4)],
        748: [(341, 288, 4)],
        819: [(489, 845, 8), (492, 1500, 4), (494, 1500, 3), (494, 1500, 4), (503, 1500, 4),
              (537, 845, 8), (633, 1500, 4)],
        904: [(489, 1500, 4), (537, 1500, 4), (633, 1500, 3)],
    },
}
CONTROL = ((1500, 3), (288, 4), (1448, 9), (1052, 12),
           (819, 51), (904, 51), (280, 14), (748, 0))


def census(paths, cuts, *, expected=EXPECTED):
    if tuple(paths) != k.PATHS or any(not a or tuple(sorted(set(a))) != a
                                      or not set(a) <= set(paths) for a in cuts):
        raise ValueError('bad reachability or exclusion')
    left = list(b.survivors(paths, cuts, 2))
    counts = Counter({n: v[0] for n, v in expected.items()})
    counts.update({6: 358, 7: 130, 8: 26, 9: 2})
    if len(left) != len(set(left)) or Counter(map(len, left)) != counts:
        raise ValueError('different upper sets')
    return {n: sorted(a for a in left if len(a) == n) for n in expected}


def assign(groups, targets, rivals, rows, default, special):
    losses = six.losses(groups, targets, rivals, rows)
    if (any(len(a) != len(targets) for a in groups)
            or groups != sorted(groups) or any(tuple(sorted(set(a))) != a for a in groups)):
        raise ValueError('different region order or size')
    positions = {a: h for h, a in enumerate(groups)}
    open_keys = {(positions[a], i, rivals[i].index(v)): (a, i, v)
                 for (a, i, v), tag, _ in rows if tag == 'unprotected'}
    plan = {}
    for spare, indexes in special.items():
        for index in indexes:
            if index not in open_keys:
                raise ValueError('missing or repeated exception')
            plan[open_keys.pop(index)] = spare
    plan.update(dict.fromkeys(open_keys.values(), default))
    return losses, plan


def obligations(n, groups, rivals, rows, alternatives):
    targets = WATCH[:n]
    losses, plan = assign(groups, targets, rivals, rows, DEFAULT[n], SPECIAL[n])
    kept = [key for key, tag, _ in rows if tag == 'unprotected']
    keys = small.match(targets, kept, plan, alternatives)
    counts = len(groups), len(rows), len(kept), len(losses), len(keys)
    if counts != EXPECTED[n]:
        raise ValueError('unexpected coverage')
    return keys


def control(data, truth, choices, leader, ids, rivals):
    if ids != (547, 1049, 1315) or len({i for i, _ in CONTROL}) != 8:
        raise ValueError('changed control')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    blocks = [g.q.build(data, i, truth, pool, k.ends) for i in ids]
    for i, index in CONTROL:
        blocks.append(g.q.build(data, i, rivals[i][index], [leader], k.ends))
    tag, weights = g.q.strict(data, blocks, truth, ids, endpoints=k.ends)
    if tag != 'witness':
        raise ValueError('missing simultaneous control')
    return weights


def report(root, truth, choices, views):
    data, paths, cuts, _, leader, prior, _ = six.prepare(root, truth, choices, views)
    levels = census(paths, cuts)
    spares = set(DEFAULT.values()) | {j for special in SPECIAL.values() for j in special}
    owner, rivals = g.s.n.m.challengers(choices, data, endpoints=k.ends,
                                        indices=sorted(spares | set(WATCH)))
    if owner != leader or leader == truth or len(rivals[296]) != 117:
        raise ValueError('different original word or reserve')
    for n, groups in levels.items():
        scan = six.certificates(data, truth, choices, leader, groups, WATCH[:n], prior)
        watched, rows = next(scan), list(scan)
        if any(watched[i] != rivals[i] for i in WATCH[:n]):
            raise ValueError('changed challenger order')
        keys = obligations(n, groups, watched, rows, rivals)
        checks = list(g.joint(truth, choices, data, leader, keys, endpoints=k.ends))
        g.verify_joint(keys, checks)
        print(n, EXPECTED[n], 'joint exclusions verified', len(checks), flush=True)
        prior.extend(rows)
    ids = levels[3][433]
    z = control(data, truth, choices, leader, ids, rivals)
    scores = six.u.d.rank_all(truth, leader, data, ids, z, root/'vote', root/'rank')
    if scores[0] != 3 or scores[1] < 3:
        raise ValueError('control contradicts bound')
    print('Eight simultaneous losses', scores)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
