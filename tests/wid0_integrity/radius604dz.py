# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-check a fixed discrepancy radius on saved and separate payloads."""
from silent604dy import (Path, sys, np, roster, audit, arguments, fragment604ac,
                         patch, word, pack, compare, counts)
from consensus604dv import roster as selected

FRESH = (4802704, 4801571, 4903364, 4905631)


def distance(stock, a, b):
    return max((stock^a).bit_count(), (stock^b).bit_count())


def classify(d, prefix, record):
    t, ref, arms = record
    seed = t[0]
    omit = -1
    if prefix == 'dw':
        change, = d.glob(f'dv-{seed}-*.npz')
        omit = int(change.stem.split('-')[-1])
    result = []
    for j in range(len(ref)//10):
        if j == omit:
            continue
        with np.load(d/f'{prefix}-{seed}-{j}.npz') as z:
            a, b, _ = compare(z['corr'], z['used'], z['first'], z['soft'])
            stock = int(z['winner'])
            assert stock == pack(arms[0][-1], j)
            x, y = word(a), word(b)
            value = distance(stock, x, y)
            assert int(z['target']) == pack(ref, j)
            errors = (stock^int(z['target'])).bit_count()
        if value or errors:
            print(seed, j, errors, value, 'agree', x == y, flush=True)
        result.append((errors > 0, value > 2))
    return np.array(result, dtype=bool)


def report(d, prefix, group):
    out = [classify(d, prefix, r) for _, r in group]
    print('words', counts(np.vstack(out)), 'messages with residual damage',
          counts(np.array([x.any(0) for x in out])), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    group = roster(root, (-1,), FRESH)
    with patch.object(fragment604ac, 'args', arguments):
        for order, record in group:
            audit(d, order, record)
    report(d, 'dy', group)
    report(d, 'dw', selected(root))
    report(d, 'dy', roster(root))
