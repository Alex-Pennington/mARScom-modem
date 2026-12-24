# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Hold sample support fixed and compare native and
preamble spacing on the stop from the reused 5301117 channel."""
from audit534 import (ROOT, np, block, evaluate, read, BANDS, map529, shape,
                      competition, diagnose, outcome, inspect, EPS)
from complete534 import guarded
from audit534 import project, quadratic, unpack, word


def compare():
    seed, index = 5341205, 2
    rec = read(seed)
    fit = evaluate(rec)['blind']
    band, = {r[1] for r in fit['choices']}
    grid = map529.grid(seed, 'stock', index)
    assert grid.lag == rec.delay == 11 and fit['accepted'] == 10
    assert all(len(set(block(seed, j)[1])) == 1 for j in range(index))
    _, base = block(seed,index)
    for lag in (rec.delay, fit['accepted']):
        z = shape(grid, BANDS[band], rec.frequency, lag)
        pick, detail = competition(z, base)
        words, _, _, best, _, _, _ = detail
        scores = guarded(z,words)
        margin = scores[words == best[1]][0]-scores[words != best[1]].max(0)
        print('lag', lag, 'full margins', np.round(1000*margin,4), flush=True)
        if pick is not None and min(margin) > EPS:
            out, diffs = inspect(seed,{index:(base[2],pick,True,3)})
            ref = (ROOT/str(seed)/'reference').read_text()
            print('counterfactual', out[3], diffs, outcome(out,ref,'dual'),flush=True)
        diagnose(seed, index, detail)


def common():
    seed, index = 5341205, 2
    rec = read(seed)
    fit = evaluate(rec)['blind']
    band, = {r[1] for r in fit['choices']}
    grid = map529.grid(seed, 'stock', index)
    _, base = block(seed, index)
    models = {}
    lists = [np.array(base)]
    for lag in (rec.delay, fit['accepted']):
        models[lag] = shape(grid, BANDS[band], rec.frequency, lag)
        for bank in (models[lag], shape(grid, None, 0, lag)):
            lists.extend(project(bank,j)[0] for j in range(3))
    words = np.unique(np.concatenate(lists))
    scores = {d:np.hstack([quadratic(model,words), guarded(model,words)])
              for d,model in models.items()}
    ref = unpack((ROOT/str(seed)/'reference').read_text())
    truth = word(ref[40*index:40*(index+1)])
    for d,v in scores.items():
        delta = v[words == truth][0]-v[words != truth].max(0)
        print(d, 'common', len(words), 'rank', 1+(v>v[words == truth]+EPS).sum(0),
              'truth margins', np.round(1000*delta, 4), flush=True)


if __name__ == '__main__':
    compare()
    common()
