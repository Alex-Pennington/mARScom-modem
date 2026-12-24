# SPDX-License-Identifier: GPL-3.0-or-later
"""Evaluate guarded local and quadratic predictions for every projected word.
The noiseless reference is used only to describe the result after selection.
"""
from time import process_time
from audit525 import digits
from audit534 import (np, read, evaluate, BANDS, map529, shape, project, block,
                      metrics, smooth, ROOT, unpack, word, json, EPS)


def guarded(grid, candidates):
    """Use sufficient statistics over disjoint symbol segments for fast refits."""
    n = grid.y.shape[1]
    support = np.arange(n) + grid.start
    basis = np.polynomial.legendre.legvander((support+.5)/1280-1, 2)
    lo = np.arange(40)*64
    hi = lo+64
    # Store whole-symbol and adjacent guard contributions. The same three
    # observation columns yield early, center and late predictions.
    cuts = []
    for bank in grid.bank:
        active = np.flatnonzero((bank != 0).any((0, 1)))
        cuts.append(slice(active[0], active[-1]+1))
    def bounds(left, right):
        return [slice(max(0, int(a-grid.start)), max(0, int(b-grid.start)))
                for a, b in zip(left, right)]
    tests = bounds(lo, hi)
    left_guard = bounds(lo-grid.guard, lo)
    right_guard = bounds(hi, hi+grid.guard)
    assert sum(len(support[sl]) for sl in tests) == n
    energy = (abs(grid.y)**2).sum(1)
    encoded = digits((candidates[:, None] >> np.arange(40)) & 1)
    values = []
    for start in range(0, len(candidates), 48):
        group = encoded[start:start+48]
        x = np.zeros((len(group), 2, n), complex)
        for i, sl in enumerate(cuts):
            x[:, :, sl] += grid.bank[i, group[:, i], :, sl]
        design = (x[:, :, :, None]*basis).transpose(0, 1, 3, 2).reshape(len(group), 6, n)
        def stats(parts):
            result = np.empty((len(group), 40, 6, 9), complex)
            for i, sl in enumerate(parts):
                a = design[:, :, sl]
                result[:, i, :, :6] = a.conj() @ a.transpose(0, 2, 1)
                result[:, i, :, 6:] = a.conj() @ grid.y[:, sl].T
            return result
        test = stats(tests)
        omit = test + stats(left_guard) + stats(right_guard)
        prefix = np.pad(test.cumsum(1), ((0, 0), (1, 0), (0, 0), (0, 0)))
        j = np.arange(40)
        local = prefix[:, np.minimum(40, j+3)] - prefix[:, np.maximum(0, j-2)]
        def predict(train, columns):
            fit = (train-omit)[:, :, columns, :]
            held = test[:, :, columns, :]
            coef = np.linalg.solve(fit[:, :, :, columns], fit[:, :, :, 6:])
            delta = 2*held[:, :, :, 6:] - held[:, :, :, columns] @ coef
            return (coef.conj()*delta).real.sum((1, 2))/energy
        values.append(np.column_stack([predict(local, [0, 3]),
                                       predict(prefix[:, -1:], list(range(6)))]))
    values = np.vstack(values)
    # Direct least squares for every winner, runner-up and fixed sentinels.
    checks = set(np.argsort(-values, axis=0)[:2].ravel()) | {0, len(values)//2, len(values)-1}
    for i in checks:
        w = candidates[i]
        direct = np.r_[metrics(grid, w)[3:]+1, smooth(grid, w)]
        np.testing.assert_allclose(values[i], direct, atol=1e-10, rtol=0)
    return values


def compare(seed):
    p = ROOT/str(seed)
    index = json.loads((p/'receiver').read_text())[4][0][4]
    rec = read(seed)
    fit = evaluate(rec)['blind']
    bands = {r[1] for r in fit['choices']}
    assert fit['accepted'] == rec.delay != 0 and len(bands) == 1
    grid = map529.grid(seed, 'stock', index)
    matched = shape(grid, BANDS[bands.pop()], rec.frequency, grid.lag)
    pools = [project(z, j)[0] for z in (matched, grid) for j in range(3)]
    candidates = np.unique(np.concatenate(pools+[np.array(block(seed, index)[1])]))
    start = process_time()
    v = guarded(matched, candidates)
    elapsed = process_time()-start
    picks = candidates[v.argmax(0)]
    truth = word(unpack((p/'reference').read_text())[40*index:40*(index+1)])
    pos = np.flatnonzero(candidates == truth).item()
    margin = v[pos]-v[candidates != truth].max(0)
    print(seed, len(candidates), 'CPU', round(elapsed, 3),
          'errors', [int(w ^ truth).bit_count() for w in picks],
          'truth rank', 1+(v > v[pos]+EPS).sum(0),
          'margin per thousand', np.round(1000*margin, 6), flush=True)


if __name__ == '__main__':
    compare(5334201)
    compare(5330304)
