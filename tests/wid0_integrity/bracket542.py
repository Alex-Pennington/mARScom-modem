# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-grid diagnostic. Train on the common component or on the ten
closest intervals of each agreed neighbor. Check an equal-weight sample
combination and a labelled upper reference. Width two throughout.
"""
from clock537 import build, trace
from consensus540 import receiver, reference, np, grid, passes, root
from phase537 import shifted
from transfer536 import matrix, times, estimate_gains
from list514 import paths
from rank538 import design
from evidence539 import observations
from timing541 import draws

CASES = [(5420505, 1), (5420502, 5), (5411503, 5), (5410501, 4), (5411501, 8)]


def score(model, gain, y):
    x = (model.bank*gain).sum(2)
    mean = x.mean(1, keepdims=True)
    delta = x-mean
    residual = y-mean.sum(0)
    q = (2*(delta.conj()*residual).real-abs(delta)**2).sum(2)
    bits, _, _ = paths(q, 2)
    words = bits@(1 << np.arange(40))
    rows = design(words)
    a = x.reshape(160, -1)
    value = ((2*(a.conj()@y).real-rows@(a.conj()@a.T).real)*rows).sum(1)
    winner = int(words[value.argmax()])
    return words, winner


def test(s, i):
    tau = trace(s, None)
    z, base, band, delay, f = receiver(s, i)
    model = shifted(z, band, f, delay, 0)
    t = times(model)
    common = model.bank.mean(1).sum(0).T
    side = []
    for k in (-1, 1):
        j = i+k
        old = passes(s, j, root, 'stock')
        assert len(set(old)) == 1
        neighbor = grid(s, j, root, 'stock')
        m = shifted(neighbor, band, f, delay, tau[j]-tau[i])
        u = times(m) + 2*k
        keep = abs(u) < 1.5
        side.append((matrix(m, old[2])[keep], m.y[:, keep], u[keep]))
    x = np.vstack([row[0] for row in side])
    y = np.hstack([row[1] for row in side])
    u = np.concatenate([row[2] for row in side])
    truth = reference(s, i)
    _, _, clean = observations(s, i, z, (truth, next(w for w in base if w != truth)))
    targets = draws(s, i, z, 5423001, f) if s == 5420505 else z.y[None]
    records = []
    for target in targets:
        def gain(a, b, coord):
            return estimate_gains(a, b, coord, t, 2)[:, 1]
        fits = [gain(common, target, t), gain(x, y, u),
                gain(np.vstack([common, x]), np.hstack([target, y]), np.r_[t, u]),
                gain(common, np.tile(clean, (3, 1)), t),
                gain(matrix(model, truth), np.tile(clean, (3, 1)), t)]
        row = []
        for g in fits:
            words, winner = score(model, g, target[1])
            row.append((int(truth in words), int(winner^truth).bit_count()))
        records.append(row)
    print(s, i, 'listed / winner errors, common side combined clean-common clean-labelled',
          records[0], flush=True)
    if len(records)>1:
        print('fresh center only, listed / wins', [(sum(a for a,b in col), sum(b==0 for a,b in col))
                                                   for col in zip(*records[1:])], flush=True)


if __name__ == '__main__':
    build()
    for case in CASES:
        test(*case)
