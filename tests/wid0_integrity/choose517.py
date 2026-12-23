# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare guarded voting alone, proposal-trained confirmation and
confirmation under both native training words at fixed stock EOM."""
from predict517 import capture, panel, inputs, offsets, shift, evaluate, np, digits, read
from train516 import held, rake
from gate516 import unpack


def choose(v, adj, native):
    bits, soft, corr, used = native
    first, stock = digits(bits)
    assert np.max(abs(rake(corr, used, first)-soft[1])) < 1e-10
    bank = shift(v)
    winners = []
    for k in offsets(v, adj, bank)[1:]:
        order, terms, _ = evaluate(v, bank(k))
        score = terms[:, 3].sum(0)
        assert np.isfinite(score).all()
        if np.count_nonzero(score == score.max()) != 1:
            return None, 'tie', []
        winners.append(order[score.argmax()])
    if winners[0] != winners[1]:
        return None, 'split', []
    j = winners[0]
    if np.array_equal(stock, v.d[j]):
        return None, 'stock', []
    gaps = held(corr, used, stock, v.d[j])
    if gaps[1] <= 0:
        label = 'base veto'
    elif gaps[0] <= 0:
        label = 'proposal only'
    else:
        label = 'accept'
    return j, label, gaps


def select(v, adj, native):
    j, label, gaps = choose(v, adj, native)
    if j is None:
        return None, label
    print('native margins', np.round(gaps, 6).tolist(), flush=True)
    return unpack(v.d[j]), label


if __name__ == '__main__':
    for t, i in panel:
        z, adj = capture(t, i)
        j, label, gaps = choose(inputs(z), adj, read(t, i))
        print(t[0], t[2], i, int(z.errors[z.ini]), label,
              int(z.errors[j]) if j is not None else '-', np.round(gaps, 6).tolist(), flush=True)
