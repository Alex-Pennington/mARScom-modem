# SPDX-License-Identifier: GPL-3.0-or-later
"""Test paired coherent support for changes without reselecting winners."""
from ordering604cr import alternative, np, Path, sys
from novel604cy import RANKS, original
from score604cz import select


def support(scores):
    assert scores.shape == (2, 4) and np.isfinite(scores).all()
    gap = scores[1]-scores[0]
    return gap, bool((gap > 1e-10).all())


def report(source, native, extra):
    changed = 0
    for seed, j in RANKS:
        for a in (0, 1):
            with np.load(native/f'cn-{seed}-{a}-{j}.npz') as z:
                old, initial = original(z), int(z['ids'][1536])
            with np.load(extra/f'cz-{seed}-{j}-{a}.npz') as z:
                t = int(z['target'])
                q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
                w, v = select(old, z['ordered'].tolist(), q)
                assert w == int(z['winner'])
            if w == v:
                continue
            changed += 1
            scores = alternative(source, seed, j, a, t, initial, np.array([w, v]))
            gap, ok = support(scores)
            print(seed, j, a, (v^t).bit_count(), gap.tolist(), ok)
    assert changed == 3


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
