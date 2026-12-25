# SPDX-License-Identifier: GPL-3.0-or-later
"""Test whether a shared frequency error can explain poor quadratic fits.
Use a labelled and clean training upper bound, then the same grid with
only received common Walsh components. Freeze the shift at zero.
"""
from bracket542 import CASES, receiver, reference, shifted, np, times, matrix, observations, score


def profile(x, y, t, degree, frequencies):
    basis = np.polynomial.legendre.legvander(t, degree)
    a = (x[:, :, None]*basis[:, None, :]).reshape(len(t), -1)
    seconds = t*1280/4800
    rotation = np.exp(2j*np.pi*seconds[:, None]*frequencies)
    data = y[:, None]*rotation.conj()
    coef = np.linalg.lstsq(a, data, rcond=None)[0]
    residual = (abs(data-a@coef)**2).sum(0)/np.vdot(y, y).real
    k = residual.argmin()
    g = (coef[:, k].reshape(2, -1)@basis.T)*rotation[:, k]
    return float(frequencies[k]), float(residual[k]), g


def test(s, i):
    z, base, band, delay, f = receiver(s, i)
    m = shifted(z, band, f, delay, 0)
    truth = reference(s, i)
    _, _, clean = observations(s, i, z, (truth, next(w for w in base if w != truth)))
    x = matrix(m, truth)
    common = m.bank.mean(1).sum(0).T
    t = times(m)
    sweep = np.arange(-24, 25)/8
    print(s, i, 'receiver Hz', round(f, 4), flush=True)
    for degree, frequencies in [(2, np.zeros(1)), (2, sweep), (4, np.zeros(1))]:
        freq, residual, _ = profile(x, clean, t, degree, frequencies)
        chosen, _, g = profile(common, z.y[1], t, degree, frequencies)
        words, winner = score(m, g, z.y[1])
        print(degree, 'clean Hz/fraction, common Hz/listed/errors', freq, round(residual, 5),
              chosen, int(truth in words), int(winner^truth).bit_count(), flush=True)


if __name__ == '__main__':
    for case in CASES:
        test(*case)
