# SPDX-License-Identifier: GPL-3.0-or-later
"""Candidate-conditioned neighbor prediction, no receiver changes."""
from diversity604ea import Path, sys, np, roster, FRESH, pack, encoded, digits, union, rescore, listing
from digit604bv import coherent


def scaled(soft):
    # Normalize large path sums by an exact power of two. Preserve ordering.
    total = np.abs(soft).sum()
    assert np.isfinite(total)
    shift = max(0, int(np.frexp(total)[1])-14)
    reduced = np.ldexp(soft, -shift)
    np.testing.assert_array_equal(np.ldexp(reduced, shift), soft)
    return reduced


def predict(c, used, labels):
    pos = np.arange(40)
    kernel = np.maximum(0., 9-np.abs(pos[:, None]-pos))
    np.fill_diagonal(kernel, 0.)
    kernel /= kernel.sum(axis=1, keepdims=True)
    active = np.any(used, axis=0)
    assert active.any()
    z = c[:, active, :].transpose(0, 2, 1)[pos, labels]
    prediction = kernel @ z
    return (z*prediction.conj()).real.sum(axis=(1, 2))


def check(d, record, prefix="dy", omit=None):
    t, truth, arms = record
    seed = t[0]
    out = []
    for j in range(len(truth)//10):
        if j == omit:
            continue
        with np.load(d/f'{prefix}-{seed}-{j}.npz') as z:
            c, used, stock = z['corr'], z['used'], int(z['winner'])
        assert stock == pack(arms[0][-1],j)
        mask = union(used)
        source = listing(scaled(rescore(c, mask, encoded(stock))))[0]
        words = np.unique(np.r_[source, stock])
        labels = digits((words[:,None] >> np.arange(40)) & 1)
        scores = predict(c, used, labels)
        assert np.isfinite(scores).all()
        order = np.lexsort((-words, -scores))
        win = int(words[order[0]])
        target = pack(truth,j)
        ranking = words[order].tolist()
        for w in {stock, win, int(source[0]), target}:
            if w not in ranking:
                continue
            k = int(np.searchsorted(words,w))
            full = coherent(c, mask, labels[k])
            direct = full[np.arange(40),labels[k]].sum()
            np.testing.assert_allclose(scores[k], direct, rtol=1e-12, atol=1e-10)
        ranks = [ranking.index(w)+1 if w in ranking else None for w in (target,stock)]
        out.append((stock == target, win == target, stock == win, target in ranking))
        if stock != target or win != target:
            print(seed, j, 'ranks', ranks, 'errors', (win^target).bit_count(),
                  'same', stock == win, flush=True)
        np.savez(d/f'eb-{seed}-{j}.npz', words=words, scores=scores, target=target, stock=stock)
    print(seed, 'n, exact before, after, same, covered', len(out), np.sum(out,0), flush=True)
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    rows = [r for _, record in roster(root, (-1,), FRESH) for r in check(d, record)]
    assert len(rows) == 28
    print('all', np.sum(rows,0))
