"""Restrict the penalty-zero path to deep attenuation on both branches."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from fixed730 import captures, nearest, paths, points, tally


def select(q, y, z):
    g4, _, g = paths(q, y)
    h4, _, h = paths(q, z)
    raw = nearest(q, y)
    agree = raw == nearest(q, z)
    base = np.where(agree & (np.minimum(g4, h4) >= .90), raw,
                    nearest(q, (y/g4+2*z/h4)/3))
    deep = np.maximum(g, h) < .50
    fixed = nearest(q, z/h)
    blend = nearest(q, (y/g+2*z/h)/3)
    return deep, dict(base=base, blend=np.where(deep, blend, base),
                      fixed=np.where(deep, fixed, base))


def audit(q, rows):
    seen = set()
    totals = defaultdict(Counter)
    for key, y, z, native, ref, n in rows:
        assert key not in seen
        seen.add(key)
        deep, predictions = select(q, y, z)
        group = 'zero' if key[1] == '00' else 'main'
        original = predictions['base'][:n] != ref[:n]
        for name, out in predictions.items():
            wrong = out[:n] != ref[:n]
            bits, gain, loss, new, tail = tally(out, native, ref, n)
            stats = totals[group, name]
            stats.update(n=1, hit=int(deep[:n].any()), positions=int(deep[:n].sum()),
                         native_wrong=int((native[:n] != ref[:n]).any()),
                         restored=int(gain), lost=int(loss), new=int(new), tail=int(tail),
                         wrong=int(wrong.any()), bits=bits,
                         gain725=int(original.any() and not wrong.any()),
                         loss725=int(wrong.any() and not original.any()),
                         new725=int((wrong & ~original).sum()),
                         outside=int((wrong & ~deep[:n]).sum()))
            assert np.array_equal(out[~deep], predictions['base'][~deep])
            if group == 'zero' and new:
                print(*key, name, 'new', np.flatnonzero(wrong & (native[:n] == ref[:n])).tolist())
            if wrong.any() and name != 'base' and group == 'main':
                print(*key, name, bits, 'wrong', np.flatnonzero(wrong).tolist(),
                      'outside', np.flatnonzero(wrong & ~deep[:n]).tolist(),
                      'new', np.flatnonzero(wrong & (native[:n] == ref[:n])).tolist())
    for key, s in sorted(totals.items()):
        assert s['wrong'] == s['native_wrong']-s['restored']+s['lost']
        assert s['wrong'] == totals[key[0], 'base']['wrong']-s['gain725']+s['loss725']
        print(*key, dict(s))
    return totals


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    q = points(Path(sys.argv[1]))
    sums = audit(q, captures(q, list(map(Path, sys.argv[2:]))))
    for group, rows, wrong, bits in [('main', 175, 88, 62), ('zero', 9, 9, 431)]:
        s = sums[group, 'base']
        assert (s['n'], s['native_wrong'], s['bits']) == (rows, wrong, bits)
