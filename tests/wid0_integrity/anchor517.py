# SPDX-License-Identifier: GPL-3.0-or-later
"""Can a previous-block gain anchor remove the phase dependence?
Use the same four earlier intervals for every held group. Leave
one full interval between training and the target. No label feedback."""
from types import SimpleNamespace
from phase517 import phases, last, other, draw, repair
from predict517 import capture, inputs, shift, offsets, rank, words, modes, np, read
from choose517 import choose
from train516 import held


def audit(t):
    prev, prev_adj = capture(t, 6)
    z, adj = capture(t, 7)
    p, v = inputs(prev), inputs(z)
    candidate, label, _ = choose(p, prev_adj, read(t, 6))
    anchor = candidate if label in ('accept', 'proposal only') else prev.ini
    ids = list(dict.fromkeys([prev.ini, anchor]))
    bank, prev_bank = shift(v), shift(p)
    assert np.array_equal(adj[0][1], p.y[1])
    assert p.count == v.count and p.skip == v.skip
    bins = np.searchsorted(v.lo, np.arange(v.count), side='right')-1
    keep = (bins >= 35) & (bins < 39)
    left_bins = bins[keep]-40
    basis = modes(SimpleNamespace(count=p.count, skip=p.skip-40*64)).T[keep]
    y = np.r_[p.y[1][keep], v.y[1]]
    position = np.r_[left_bins, bins]
    _, _, corr, used = read(t, 7)
    for k in offsets(v, adj, bank)[1:]:
        A = bank(k)
        s, _, penalty = rank(v, A, lambda x: x)
        order = np.argsort(-s)[:16]
        X = (words(v)[order] @ A)[:, :, None]*modes(v).T
        # Align the previous template to the same hypothesized origin.
        earlier = prev_bank(adj[0][0]-(adj[1][0]-k-5120))
        for j in ids:
            known = (words(p)[j] @ earlier)[keep, None]*basis
            design = np.concatenate([np.broadcast_to(known, (len(X), *known.shape)), X], axis=1)
            scores = np.array([phases(design, y, position, penalty, origin)[:, -1].sum(0)
                               for origin in range(4)])
            winners = order[scores.argmax(1)]
            mean = order[scores.mean(0).argmax()]
            margin = held(corr, used, v.d[z.ini], v.d[mean])[1]
            print(t[2], round(float(k), 5), 'previous errors', int(prev.errors[j]),
                  'ranks', (scores.argmax(1)+1).tolist(), 'gap12',
                  (scores[:, 0]-scores[:, 1]).round(3).tolist(),
                  'mean errors', int(z.errors[mean]), 'confirmation', round(margin, 5),
                  'unanimous', bool(np.all(winners == mean)), flush=True)


if __name__ == '__main__':
    for key in (last, other, draw, repair):
        audit(key)
