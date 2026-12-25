# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Reorder native parents with the preamble filter.
Keep all native parents, score their top-eight neighborhoods with the
original two-finger receiver, and require independent wide-bank agreement.
"""
from banks541 import evaluate, leaves, shifted, np, root
from guarded541 import stock, sha256, read, estimate, BANDS, patch


def rescore(z, band, frequency, bank):
    parents = bank[2:, 0].astype(np.int64)
    shaped = shifted(z, band, frequency, z.lag, 0)
    filtered = evaluate(shaped, parents)
    order = np.lexsort((parents, filtered))[::-1]
    standard = leaves(parents)
    reordered = leaves(parents[order])
    union = np.union1d(standard, reordered)
    scores = evaluate(z, union)
    np.testing.assert_allclose(scores[np.searchsorted(union, parents)],
                               bank[2:, 1], atol=1e-10, rtol=0)

    def choose(pool):
        values = scores[np.searchsorted(union, pool)]
        return int(pool[np.lexsort((pool, values))[-1]])

    assert choose(standard) == int(bank[1, 0])
    return choose(reordered)


def trial(seed):
    path = root / str(seed)
    assert sha256((path/'audio').read_bytes()).hexdigest() == (path/'ready').read_text()
    record = stock.json.loads((path/'receiver').read_text())[-1][0]
    changed = [i for i in range(record[4]) if len(set(stock.block(seed, i)[1])) > 1]

    def proposal(z, base):
        if len(changed) != 1 or base[0] != base[1] or base[1] == base[2]:
            return None, 'no isolated overwrite of agreement'
        i = changed[0]
        assert tuple(base) == tuple(stock.block(seed, i)[1])
        native, wide = [np.fromfile(path/f'bank.{kind}.{i}').reshape(-1, 2)
                        for kind in ('native', 'wide')]
        assert int(native[1, 0]) == base[2]
        if int(wide[1, 0]) != base[0]:
            return None, 'wide disagrees'
        r = read(seed)
        band = BANDS[estimate(r)[-1][0]]
        winner = rescore(z, band, r.frequency, native)
        if winner != base[0]:
            return None, 'shortlist disagrees'
        return winner, 'undo'

    with patch.object(stock, 'propose', proposal):
        return stock.trial(seed)


if __name__ == '__main__':
    assert trial(5411503)[:5] == ['W', 'E', 16, 0, []]
    for s in (4806902, 5390504, 5410501, 5411501):
        assert trial(s)[-1]
