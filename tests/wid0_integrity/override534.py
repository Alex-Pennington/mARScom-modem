# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc attribution only. Diagnose a partial native correction at a
fixed EOM. Compare two path-scoring methods on identical candidate sets.
"""
from contextlib import chdir
from collections import Counter
from audit534 import (ROOT, EPS, project, map529, block, read, evaluate, BANDS,
                      shape, np, json, quadratic, unpack, word, outcome)
from flank533 import external, score
from gate530 import replay
from template533 import chips


def trace(seed, index, lags):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    assert stock[2] and stock[6] == 1 and stock[3] >= 40*(index+1)
    meta, passes = block(seed, index)
    rec = read(seed)
    fit = evaluate(rec)['blind']
    choices = Counter(row[1] for row in fit['choices'])
    band = BANDS[choices.most_common(1)[0][0]]
    grid = map529.grid(seed, 'stock', index)
    banks = [np.fromfile(p/f'bank.{name}.{index}').reshape(-1, 2)[:, 0].astype(int)
             for name in ('native', 'wide')]
    assert list(banks[0][:2]) == list(passes[1:])
    print(seed, 'q', round(meta[5], 5), 'native', grid.lag, 'folds', fit['lags'],
          'band counts', dict(choices), flush=True)
    for lag in lags:
        z = shape(grid, band, rec.frequency, lag)
        plain = shape(grid, None, 0, lag)
        pools = [project(m, j)[0] for m in [plain,z] for j in range(3)]
        words = np.unique(np.concatenate(pools+banks+[np.array(passes)]))
        values = quadratic(z, words)
        side = external(seed, index, lag, ROOT, 'stock', band, rec.frequency)
        scores = np.hstack([values, score(z, words, side)])
        picks = words[scores.argmax(0)]
        gap = np.diff(np.sort(scores, axis=0)[-2:], axis=0)[0]
        out = stock
        if (len(choices) == 1 and len(set(picks)) == 1 and picks[0] != passes[2]
                and min(gap) > EPS and min(scores.max(0)) > 0):
            out = replay(seed, stock, {index:(passes[2], int(picks[0]))})
        ref = (p/'reference').read_text()
        truth = word(unpack(ref)[40*index:40*(index+1)])
        ix = np.flatnonzero(words == truth)
        ranks = 1+(scores > scores[ix.item()]+EPS).sum(0) if len(ix) else None
        if not len(ix):
            oracle = np.array([truth])
            check = np.hstack([quadratic(z, oracle), score(z, oracle, side)])
            print('offline only, inserted rank', 1+(scores > check+EPS).sum(0), flush=True)
        print(seed, lag, 'count', len(words), 'pass errors', [int(w^truth).bit_count() for w in passes],
              'in stock/wide', [int(truth in b) for b in banks],
              'in projected', [int(truth in b) for b in pools], 'rank', ranks,
              'winner errors', [int(w^truth).bit_count() for w in picks],
              'best', np.round(1000*scores.max(0), 2), 'gap', np.round(1000*gap, 3),
              'parser', out[3], outcome(out, ref, t[8]), flush=True)


if __name__ == '__main__':
    chips()  # Cache the Walsh table before entering isolated replay scratch.
    with chdir('redraw534'):
        trace(5310201, 1, (10,9))
    trace(4806902, 2, (-20,-19))
    trace(5270602, 1, (-8,))
