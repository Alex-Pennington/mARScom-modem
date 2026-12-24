# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired local prediction sensitivity with fixed waveforms and opponents.
Only the training mask changes. Use one opposing word per timing.
"""
from copy import copy
from audit525 import matrix, validate, digits
from audit534 import (ROOT, np, json, project, shape, map529, block, evaluate, read,
                      BANDS, unpack, word)
from complete534 import guarded


def losses(grid, w, timing, guard, width=1, phase=0):
    q = copy(grid)
    q.y = np.roll(grid.y, 1-timing, axis=0)
    q.guard = guard
    return 1000*validate(q, matrix(q, w), 2, width, phase)


def inspect(seed):
    p = ROOT/str(seed)
    index = json.loads((p/'receiver').read_text())[4][0][4]
    rec = read(seed)
    fit = evaluate(rec)['blind']
    bands = {r[1] for r in fit['choices']}
    assert len(bands) == 1 and rec.delay == fit['accepted'] != 0
    z = map529.grid(seed, 'stock', index)
    matched = shape(z, BANDS[bands.pop()], rec.frequency, rec.delay)
    pools = [project(g, j)[0] for g in (matched, z) for j in range(3)]
    words = np.unique(np.concatenate(pools+[np.array(block(seed, index)[1])]))
    v = guarded(matched, words)
    # Use the common whole-block prediction winner. Select its strongest
    # local rival at each timing before examining any reference bits.
    winners = v[:, 3:].argmax(0)
    if len(set(winners)) != 1:
        print(seed, 'no common quadratic predictor', flush=True)
        return
    ix = winners[0]
    correct = word(unpack((p/'reference').read_text())[index*40:(index+1)*40])
    print(seed, 'quadratic predictor errors', int(words[ix]^correct).bit_count(),
          'native guard', z.guard, flush=True)
    for j in range(3):
        rival = max((k for k in range(len(words)) if k != ix), key=lambda k:v[k,j])
        a, b = words[ix], words[rival]
        codes = digits((np.array([[a], [b]]) >> np.arange(40)) & 1)
        def contrast(gap, width=1, phase=0):
            return losses(matched, b, j, gap, width, phase)-losses(matched, a, j, gap, width, phase)
        parts = contrast(z.guard)
        np.testing.assert_allclose(parts.sum(), 1000*(v[ix,j]-v[rival,j]), atol=1e-8, rtol=0)
        margins = [contrast(z.guard+offset).sum() for offset in (-1,0,1,4,8)]
        paired = [contrast(z.guard, 2, phase).sum() for phase in (0,1)]
        print(seed, j, 'rival errors', int(b^correct).bit_count(),
              'changed Walsh', np.flatnonzero(codes[0]!=codes[1]),
              'min/max fold', parts.argmin(), round(parts.min(),5), parts.argmax(), round(parts.max(),5),
              'negative after removing one fold', int((parts.sum()-parts<0).sum()),
              'gaps', np.round(margins,5), 'pairs', np.round(paired,5), flush=True)


if __name__ == '__main__':
    inspect(5334201)
    inspect(5330304)
    inspect(5310201)
    inspect(5331204)
