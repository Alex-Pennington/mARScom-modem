"""I23. Compare fixed taps and consensus rules on retained paired observations."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

from penalty729 import captures, nearest, paths, points, tally


def branch(q, y, z):
    g = list(paths(q, y))[-1]
    h = list(paths(q, z))[-1]
    left, right = nearest(q, y), nearest(q, z)
    return y/g, z/h, g, h, left, right


def rules(q, a, b, g, h, left, right):
    agree = left == right
    keep = {'both': agree & (np.minimum(g, h) >= .90),
            'either': agree & (np.maximum(g, h) >= .90)}
    for name, v in [('blend', (a+2*b)/3), ('fixed', b)]:
        out = nearest(q, v)
        for logic, mask in keep.items():
            yield name+'_'+logic, np.where(mask, left, out)


def audit(q, files):
    seen = set()
    totals = defaultdict(Counter)
    for key, y, z, native, ref, n in captures(q, files):
        assert key not in seen
        seen.add(key)
        group = 'zero' if key[1] == '00' else 'main'
        state = branch(q, y, z)
        pred = dict(rules(q, *state))
        prior = pred['blend_both'][:n] != ref[:n]
        for name, out in pred.items():
            bits, restore, lost, new, tail = tally(out, native, ref, n)
            wrong = out[:n] != ref[:n]
            changed = out != pred['blend_both']
            s = totals[group, name]
            s.update(inputs=1, wrong=int(wrong.any()), bits=bits, restored=int(restore),
                     losses=int(lost), new=int(new), tail=int(tail),
                     recovered=int(prior.any() and not wrong.any()),
                     displaced=int(wrong.any() and not prior.any()),
                     new_vs_blend=int((wrong & ~prior).sum()),
                     changed=int(changed[:n].sum()))
            if group == 'main' and wrong.any():
                print(*key, name, bits, 'wrong', np.flatnonzero(wrong).tolist(),
                      'new vs native', np.flatnonzero(wrong & (native[:n] == ref[:n])).tolist())
    assert len(seen) == 184
    for key, stats in sorted(totals.items()):
        main = key[0] == 'main'
        base = totals[key[0], 'blend_both']
        assert stats['inputs'] == (175 if main else 9)
        assert (base['wrong'], base['bits']) == ((3, 3) if main else (9, 360))
        assert stats['wrong'] == base['wrong']+stats['displaced']-stats['recovered']
        print(*key, dict(stats))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), list(map(Path, sys.argv[2:])))
