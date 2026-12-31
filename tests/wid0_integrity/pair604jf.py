# SPDX-License-Identifier: GPL-3.0-or-later
"""Test whether the seven oracle truth votes survive coupling within each digit."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import assign604jd as d

cube = d.t.reach.cube


def endpoints(views, index):
    base, _, raw, full, exposed = views
    if (exposed.shape != (80,) or exposed.dtype != bool or exposed.sum() != 58
            or not np.all(exposed[d.c.ORDER[::2]] == exposed[d.c.ORDER[1::2]])):
        raise ValueError('unexpected free mask')
    return cube.endpoints(np.where(exposed, raw[index], base[index]),
                          np.where(exposed, full[index], base[index]))


def bounds(truth, choices, views, save=None):
    reserved, _ = d.split(truth, choices)
    rivals = sorted(set().union(*(group.keys() for group in choices.values()))-{truth})
    seen = []
    for i in sorted(reserved):
        a, b = endpoints(views, i)
        if d.t.reach.checked(cube.favorable(truth, a, b)) != (truth, 1):
            raise ValueError('changed independent extreme')
        proof = cube.solve(truth, rivals, a, b)
        tag = cube.verify(truth, a, b, proof)
        if tag == 'unique':
            if d.t.reach.checked(cube.combine(a, b, proof[2])) != (truth, 1):
                raise ValueError('invalid coupled witness')
        if save is not None:
            save(i, proof)
        seen.append((i, tag))
    return seen


def requirement(available):
    if not 0 <= available <= 7:
        raise ValueError('invalid vote count')
    if available <= 1:
        return None
    return available-1, d.f.capacity(1536, available, 222)[0]


EXPECTED = [(118, 'single'), (253, 'unique'), (407, 'unique'), (547, 'unique'),
            (644, 'unique'), (974, 'unique'), (1315, 'unique')]


def confirm(rank, truth, views, proofs):
    if sorted((i, p[0]) for i, p in proofs.items()) != EXPECTED:
        raise ValueError('access evidence differs')
    cases = []
    for i, (tag, rivals, weights) in proofs.items():
        a, b = endpoints(views, i)
        if tag == 'unique':
            cases.append((truth, truth, cube.combine(a, b, weights)))
        else:
            [rival] = rivals
            delta = cube.signs([rival])[0]-cube.signs([truth])[0]
            # Accumulate by transmitted order independently of the solver.
            lo = 0
            for j, k in d.c.ORDER.reshape(40, 2):
                lo += min(int(delta[j])*x[j]+int(delta[k])*x[k] for x in (a, b))
            if lo <= 0:
                raise ValueError('no strict rival')
    if any(x != (0, 1) for x in d.c.vote.depth.rank(rank, cases)):
        raise ValueError('suffix verification failed')
    return requirement(len(cases))


def report(root, truth, choices, views):
    proofs = {}
    seen = bounds(truth, choices, views, proofs.__setitem__)
    print('Coupled', seen, confirm(root/'rank', truth, views, proofs))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d.reproduce(Path(tmp), report)
