"""Retained I23 decisions. Isolate gain step cost with the hard step limit fixed."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

from common728 import GRID, captures, nearest, options, points, tally

PENALTIES = (4, 1, 0)


def paths(q, x):
    # Only five predecessor states per gain. Preserve ascending tie order.
    grid = np.arange(len(GRID))
    prev = grid[:, None]+np.arange(-2, 3)
    good = (prev >= 0) & (prev < len(grid))
    jump = ((prev-grid[:, None])/100)**2
    prev = np.clip(prev, 0, len(grid)-1)
    obs = np.min(abs(x[:, None, None]-GRID[:, None]*q)**2, axis=2)+.001*(GRID-1)**2
    for factor in PENALTIES:
        step = np.where(good, factor*jump, np.inf)
        best = obs[0]
        back = []
        for row in obs[1:]:
            scores = best[prev]+step
            back.append(prev[grid, scores.argmin(axis=1)])
            best = row+scores.min(axis=1)
        select = [best.argmin()]
        for pred in reversed(back):
            select.append(pred[select[-1]])
        g = GRID[select[::-1]]
        assert np.max(abs(np.diff(g))) <= .02000001
        loss = np.sum(abs(x-g*q[nearest(q, x/g)])**2+.001*(g-1)**2)
        assert abs(loss+factor*np.sum(np.diff(g)**2)-best.min()) < 1e-10
        yield g


def estimates(q, y, z):
    left, right = nearest(q, y), nearest(q, z)
    mix = (y+2*z)/3
    for factor, g, h, s in zip(PENALTIES, paths(q, y), paths(q, z), paths(q, mix), strict=True):
        for mode, a, b in [('independent', g, h), ('common', s, s)]:
            keep = (left == right) & (np.minimum(a, b) >= .90)
            raw = nearest(q, (y/a+2*z/b)/3)
            out = np.where(keep, left, raw)
            if factor == 4 and mode == 'independent':
                baseline = options(q, y, z, 25)
                assert np.array_equal(a, baseline[2]) and np.array_equal(b, baseline[3])
                assert np.array_equal(out, baseline[1])
            yield (mode, factor), out


def audit(q, paths_in):
    seen = set()
    totals = defaultdict(Counter)
    for key, y, z, native, ref, n in captures(q, paths_in):
        assert key not in seen
        seen.add(key)
        group = 'zero' if key[1] == '00' else 'main'
        predictions = dict(estimates(q, y, z))
        target = ref[:n]
        base = predictions['independent', 4][:n] != target
        for (mode, factor), out in predictions.items():
            stats = totals[group, mode, factor]
            bits, restored, lost, new, tail = tally(out, native, ref, n)
            wrong = out[:n] != target
            prev = predictions[mode, 4][:n] != target
            stats.update(inputs=1, wrong=int(wrong.any()), bits=bits, restored=int(restored),
                         lost=int(lost), new=int(new), tail=int(tail),
                         gain725=int(base.any() and not wrong.any()),
                         loss725=int(wrong.any() and not base.any()),
                         gain4=int(prev.any() and not wrong.any()),
                         loss4=int(wrong.any() and not prev.any()),
                         new4=int((wrong & ~prev).sum()))
            if wrong.any() and group == 'main':
                print(*key, mode, factor, 'bits', bits, 'positions', np.flatnonzero(wrong).tolist(),
                      'new vs 4', np.flatnonzero(wrong & ~prev).tolist(),
                      'new vs 725', np.flatnonzero(wrong & ~base).tolist())
    assert len(seen) == 184
    for key, stats in sorted(totals.items()):
        group, mode, factor = key
        assert stats['inputs'] == (175 if group == 'main' else 9)
        assert stats['wrong'] == totals[group, mode, 4]['wrong']+stats['loss4']-stats['gain4']
        if factor == 4:
            assert stats['bits'] == {('main', 'independent'): 62, ('main', 'common'): 47,
                                     ('zero', 'independent'): 431, ('zero', 'common'): 417}[group, mode]
        print(*key, dict(stats))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), list(map(Path, sys.argv[2:])))
