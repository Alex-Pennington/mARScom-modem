# SPDX-License-Identifier: GPL-3.0-or-later
"""Factor phase, model order and common-component gain contamination.
Use the 542 bracket observations for paired differences. Exact fits use
labels for diagnosis only. Neither phase selection uses the disputed word.
"""
from bracket542 import (np, receiver, reference, shifted, times, matrix,
                        estimate_gains, observations, score, draws)
from phase537 import freeze


def main():
    s, i = 5420505, 1
    phase = freeze((s, 0, (i,), None))
    z, base, band, d, f = receiver(s, i)
    truth = reference(s, i)
    _, _, clean = observations(s, i, z, (truth, base[-1]))
    targets = draws(s, i, z, 5423001, f)
    t = times(z)
    for shift in sorted({0., *phase['shifts'][str(i)]}):
        model = shifted(z, band, f, d, shift)
        common = model.bank.mean(1).sum(0).T
        labelled = matrix(model, truth)
        for degree in (2, 4):
            oracle = estimate_gains(labelled, np.tile(clean, (3, 1)), t, t, degree)[:, 1]
            pred = (labelled*oracle.T).sum(1)
            residual = float(np.linalg.norm(pred-clean)**2/np.linalg.norm(clean)**2)
            rows = []
            for target in targets:
                g = estimate_gains(common, target, t, t, degree)[:, 1]
                rows.append([])
                for gain in (g, oracle):
                    words, w = score(model, gain, target[1])
                    rows[-1].append((int(truth in words), int(w^truth).bit_count()))
            print('shift, degree, clean residual fraction', shift, degree, round(residual, 5),
                  'original common/labelled', rows[0], 'fresh listed/wins',
                  [(sum(a for a,b in col),sum(b==0 for a,b in col))
                   for col in zip(*rows[1:])], flush=True)


if __name__ == '__main__':
    main()
