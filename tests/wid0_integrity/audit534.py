# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure the cost of widening the competition on a weak SHORT stop.
Only the diagnostic mode evaluates a word behind a failed eligibility check.
"""
from collections import Counter
from time import process_time

from rank533 import quadratic
from template533 import (ROOT, np, json, project, shape, metrics, smooth, map529,
                         word, unpack, read, evaluate, BANDS, block, outcome)
from suffix532 import inspect

EXPOSED = (5334201, 5330304, 5330305, 5310204, 5320602, 5320606, 4806902, 5270602)
EPS = 1e-10


def competition(model, base):
    nominal = shape(model, None, 0, model.lag)
    rows = [project(bank, j) for bank in (model, nominal) for j in range(3)]
    leaders = {w for _, a, b in rows for w in (a, b)} | set(base)
    candidates = np.unique(np.concatenate([r[0] for r in rows] + [np.array(base)]))
    scores = quadratic(model, candidates)
    order = np.argsort(-scores, axis=0, kind='stable')
    best = candidates[order[0]]
    # Always include the top eight per timing, even when well separated.
    rivals = sorted(leaders | set(candidates[order[:8]].ravel()))
    predicted = np.stack([np.r_[metrics(model, w)[3:]+1, smooth(model, w)] for w in rivals])
    vote = np.array(rivals)[predicted.argmax(0)]
    top = int(best[1])
    delta = predicted[rivals.index(top)] - predicted[np.array(rivals) != top].max(0)
    small = np.array([w in leaders for w in rivals])
    initial = np.array(rivals)[small][predicted[small].argmax(0)]
    gap = (np.sort(scores, axis=0)[-1] - np.sort(scores, axis=0)[-2])
    accepted = (top not in base and np.all(best == top) and np.all(gap > EPS)
                and np.all(delta > EPS) and np.all(predicted.max(0) > 0))
    return top if accepted else None, (candidates, scores, initial, best, vote, delta, len(rivals))


def diagnose(seed, index, detail):
    candidates, scores, initial, best, vote, delta, size = detail
    ref = unpack((ROOT/str(seed)/'reference').read_text())
    if len(ref) < (index+1)*40:
        print(seed, 'partial or marker block')
        return
    truth = word(ref[index*40:(index+1)*40])
    ix = np.flatnonzero(candidates == truth)
    rank = 1+(scores > scores[ix.item()]+EPS).sum(0) if len(ix) else None
    def errors(picks):
        return [int(w ^ truth).bit_count() for w in picks]
    print(seed, 'pool', len(candidates), 'shortlist', size, 'rank', rank,
          'leader errors', errors(initial), 'full', errors(best), 'guarded', errors(vote),
          'center margins', np.round(1000*delta, 3), flush=True)


def decide(seed, stock, audit=False):
    index = stock[4]
    path = ROOT/str(seed)
    if stock[2] or not all(stock[:2]) or index < 1 or stock[3] != -1 or stock[6]:
        return stock, 'outside scope', None
    if len(stock[-1]) != 10*index or not (path/f'stock.{index}').exists():
        return stock, 'no complete prefix or stop', None
    meta, base = block(seed, index)
    if meta[5] >= .25 or not (base[0] != base[1] == base[2]):
        return stock, 'no weak disagreement', None
    if not meta[1]:
        return stock, 'no measured lag', None
    rec = read(seed)
    assert rec.delay == meta[1]
    fit = evaluate(rec)['blind']
    bands = Counter(r[1] for r in fit['choices'])
    band = bands.most_common(1)[0][0]
    reasons = []
    if any(len(set(block(seed, j)[1])) != 1 for j in range(index)):
        reasons.append('prefix')
    if rec.delay != fit['accepted']:
        reasons.append('lag')
    if len(bands) != 1 or not band:
        reasons.append('filter')
    if reasons and not audit:
        return stock, '+'.join(reasons), None
    grid = map529.grid(seed, 'stock', index)
    matched = shape(grid, BANDS[band], rec.frequency, rec.delay)
    pick, detail = competition(matched, base)
    if pick is None:
        reasons.append('ranking')
    if reasons:
        return stock, '+'.join(reasons), detail
    out, diffs = inspect(seed, {index:(base[2], pick, True, 3)})
    if diffs or out[6]:
        return stock, 'outside disagreement', detail
    if not out[2] or out[3] < 40*(index+1) or out[3] != 4*len(out[-1]):
        return stock, 'incomplete', detail
    return out, 'resumed', detail


def trial(seed, audit=False):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    start = process_time()
    out, reason, detail = decide(seed, stock, audit)
    elapsed = process_time()-start
    ref = (p/'reference').read_text()
    if detail:
        diagnose(seed, stock[4], detail)
    left, right = [outcome(r, ref, t[8])[0] for r in (stock, out)]
    print(seed, t[8], stock[:7], reason, left, right, out[3], 'Python CPU', round(elapsed,3), flush=True)
    return left, right


if __name__ == '__main__':
    for case in EXPOSED:
        trial(case, audit=True)
