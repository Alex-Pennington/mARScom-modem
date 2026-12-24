# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the projected-state filter with a three-list intersection.
Use the zero527 probe and its original whole-output checks."""
import sys
import numpy as np
import zero527


def intersection(z):
    first, second = zero527.passes(z)
    extra, _ = zero527.projected_list(z)
    union = np.unique(np.concatenate([first, second, extra]))
    scores = zero527.profile(z, union, z.y[1:2])[0]
    top = int(union[scores.argmax()])
    if top == z.initial or (scores == scores.max()).sum() != 1:
        return None
    if all(top in group for group in (first, second, extra)):
        return int(z.full[0]), z.initial, top
    return None


def challenge(group):
    channel, order, _, _ = list(zero527.trials('fresh'))[8]
    # Swap only the Python selection callback inside this private process.
    prior = zero527.select
    zero527.select = intersection
    try:
        if group == 'check':
            zero527.check(channel, order, 5270903, 5271003)
        elif group == 'fresh':
            for j in range(4):
                zero527.check(channel, order, 5271201+j, 5271003 if j < 2 else 5271301+j)
            for j, mode in enumerate(('single', 'dual', 'null')):
                seed = 5271401+j
                zero527.check([seed, -3, -75, -20, 1, 0, 450, 2550, mode, '10'], 1, seed, seed)
        else:
            raise ValueError(group)
    finally:
        zero527.select = prior


if __name__ == '__main__':
    challenge(sys.argv[1])
