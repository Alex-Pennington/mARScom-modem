# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound two through five correct votes with a conditional pair of reserves."""
from pathlib import Path
from tempfile import TemporaryDirectory

import floor604kn as kn
import lower604kg as kg

g, h, six = kn.g, kn.h, kn.six
WATCH = kg.WATCH
# Group count, single checks, still-open challenges, affected groups, pair checks.
EXPECTED = {2: (184, 1104, 70, 33, 950), 3: (534, 9612, 76, 44, 5047),
            4: (776, 25608, 63, 45, 5607), 5: (652, 40424, 24, 16, 4205)}
DEFAULT = {2: 279, 3: 288, 4: 845, 5: 819}
# Spare path -> (sorted group position, watched path, challenger position).
SPECIAL = {
    2: {
        288: [(108, 1500, 3), (108, 1500, 2), (108, 1500, 4), (139, 1500, 3),
              (139, 1500, 2), (139, 1500, 4), (141, 1500, 3), (141, 1500, 2),
              (141, 1500, 4), (165, 1500, 3), (165, 1500, 4), (169, 1500, 3),
              (169, 1500, 2), (169, 1500, 4)],
        845: [(112, 366, 0), (114, 366, 0), (117, 366, 0), (177, 366, 0)],
    },
    3: {
        296: [(439, 1500, 2)],
        819: [(198, 1500, 3), (417, 1500, 2), (417, 1500, 4), (437, 1500, 2),
              (494, 1500, 4)],
        845: [(434, 366, 0), (439, 366, 0)],
        1052: [(417, 1500, 3), (419, 1500, 3), (419, 1500, 2), (419, 1500, 4),
              (437, 1500, 3), (437, 1500, 4), (494, 1500, 3), (526, 1500, 3),
              (526, 1500, 4)],
    },
    4: {
        819: [(428, 1500, 4), (430, 1500, 3), (433, 1500, 3), (433, 1500, 4),
              (445, 1500, 4), (447, 1500, 3), (489, 1500, 4), (497, 1500, 4),
              (500, 1500, 3), (709, 1500, 4), (712, 1500, 4), (714, 1500, 2),
              (770, 1500, 4)],
        1052: [(447, 288, 4), (709, 1500, 3), (712, 1500, 3), (714, 1500, 3),
              (714, 1500, 4), (725, 1500, 3), (725, 1500, 4), (770, 1500, 3)],
    },
    5: {
        280: [(490, 845, 10), (504, 1500, 4), (539, 1500, 4)],
        748: [(341, 288, 4)],
        904: [(636, 845, 10)],
        1052: [(493, 845, 10), (495, 845, 10), (636, 1500, 3)],
        1448: [(166, 1500, 4)],
    },
}


def conditional(targets, kept, plan, rivals, event, other):
    """Protect one event with either of two spares. Both must be free to cover it."""
    if event not in plan or plan[event] == other:
        raise ValueError('missing event or repeated spare')
    keys = kg.small.match(targets, kept, plan, rivals)
    alternative = dict(plan)
    alternative[event] = other
    changed = kg.small.match(targets, kept, alternative, rivals)
    return keys + [key for key in changed if key[:3] == event]


def obligations(n, groups, rivals, rows, all_rivals):
    targets = WATCH[:n]
    losses, plan = kg.assign(groups, targets, rivals, rows, DEFAULT[n], SPECIAL[n])
    kept = [key for key, tag, _ in rows if tag == 'unprotected']
    controls = []
    if n == 3:
        a = groups[439]
        event = a, 1500, rivals[1500][3]
        allocation = {(i, rivals[i].index(v)): j for (b, i, v), j in plan.items() if a == b}
        # This also requires that path 279 needs no reserve in this group.
        if a != (547, 1049, 1315) or allocation != {
            (366, 0): 845, (1500, 2): 296, (1500, 3): 288, (1500, 4): 288,
        }:
            raise ValueError('different conditional group')
        keys = conditional(targets, kept, plan, all_rivals, event, 296)
        controls = [(*event, i, all_rivals[i][pos]) for i, pos in ((288, 4), (296, 411))]
    else:
        keys = kg.small.match(targets, kept, plan, all_rivals)
    if (len(groups), len(rows), len(kept), len(losses), len(keys)) != EXPECTED[n]:
        raise ValueError('different coverage')
    return keys, controls


def verify(keys, controls, rows, triple, score):
    if not controls:
        g.verify_joint(keys, rows)
        return
    if (len(controls) != 2 or controls[0][:3] != controls[1][:3]
            or controls[0][3] == controls[1][3] or not set(controls) <= set(keys)):
        raise ValueError('invalid conditional pair')
    if (len(keys) != len(set(keys)) or len(rows) != len(keys)
            or {key for key, _, _ in rows} != set(keys)):
        raise ValueError('incomplete pair checks')
    g.verify_joint([k for k in keys if k not in controls],
                   [r for r in rows if r[0] not in controls])
    a, i, v = controls[0][:3]
    for key, tag, z in rows:
        if key in controls:
            if tag != 'witness':
                raise ValueError('missing pair control')
            other = key[3]
            n, leader_votes, high, lost = score(a, z)
            partner = next(k[3] for k in controls if k[3] != other)
            if n != 3 or not 3 <= leader_votes <= high or not {i, other} <= set(lost) or partner in lost:
                raise ValueError('different control ranking')
            print('Simultaneous control', i, other, n, leader_votes, high)
    triple(a, [(i, v)] + [k[3:] for k in controls])


def exclude(data, truth, choices, leader, ids, challenges):
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})
    blocks = [g.q.build(data, i, truth, pool, h.ends) for i in ids]
    blocks += [g.q.build(data, i, v, [leader], h.ends) for i, v in challenges]
    tag, proof = g.q.strict(data, blocks, truth, ids, endpoints=h.ends)
    if tag != 'excluded':
        raise ValueError('unresolved simultaneous loss')
    g.q.confirm_many(data, truth, ids, leader, proof, h.ends, challenges)
    print('Triple excluded', len(proof), 'terms')


def report(root, truth, choices, views):
    data, cuts, _, leader, previous, _ = kn.prepare(root, truth, choices, views)
    levels = kg.census(h.k.PATHS, cuts, expected=EXPECTED)
    owner, alternatives = g.s.n.m.challengers(choices, data, endpoints=h.ends, indices=h.WATCH)
    if owner != leader or leader == truth or tuple(len(alternatives[i]) for i in h.WATCH) != h.COUNTS:
        raise ValueError('changed leader or alternatives')

    def score(a, weights):
        return kn.j.rank_all(truth, leader, data, a, weights, root/'vote', root/'rank',
                             watched=h.WATCH)

    def triple(a, challenges):
        exclude(data, truth, choices, leader, a, challenges)

    for n, groups in levels.items():
        check = kn.seven.screen(data, truth, choices, leader, previous)
        found, rows = check(groups, WATCH[:n])
        if any(found[i] != alternatives[i] for i in WATCH[:n]):
            raise ValueError('different challenger ordering')
        keys, controls = obligations(n, groups, found, rows, alternatives)
        pairs = list(g.joint(truth, choices, data, leader, keys, endpoints=h.ends))
        verify(keys, controls, pairs, triple, score)
        print('Protected', n, EXPECTED[n], flush=True)
        previous.extend(rows)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
