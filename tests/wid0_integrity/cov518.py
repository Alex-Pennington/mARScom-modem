# SPDX-License-Identifier: GPL-3.0-or-later
"""Predict covariance from a unit impulse, including interpolation.
Evaluate lag correlation on independent noise before judging any words."""
from functools import lru_cache
from noise518 import np, generate, lock, at, rawcov, apply, rms, capture, last, other


@lru_cache(maxsize=1)
def impulse():
    return generate(['impulse'])[0][9500:12200]


def covariance(position, frequency, order):
    # Each input impulse contributes the same mixer phase to both
    # samples in the product. Only post-interpolation derotation remains.
    h = impulse()
    a = position % 1
    h = (1-a)*h[:-1]+a*h[1:]
    lags = 2*np.arange(order+1)
    return np.array([np.vdot(h[:len(h)-lag], h[lag:]) for lag in lags]) * np.exp(
        -2j*np.pi*frequency*lags/9600)


def matrix(r):
    idx = np.arange(len(r))
    d = idx[:, None]-idx
    return np.where(d >= 0, r[abs(d)], r[abs(d)].conj())


def whitener(target, order, load):
    r = covariance(*target, order)
    R = matrix(r/r[0])
    return np.linalg.inv(np.linalg.cholesky(R+load*np.eye(order+1)))


def prediction(target, W):
    # Stationary output of the last FIR row, ignoring the startup rows.
    p = len(W)-1
    r = covariance(*target, p+12)
    R = matrix(r)
    bank = np.zeros((13, p+13), complex)
    for i in range(13):
        bank[i, i:i+p+1] = W[-1]
    C = bank @ R @ bank.conj().T
    return np.sqrt(np.mean(abs(C[1:, 0]/C[0, 0])**2))


def audit(noise, target):
    test = at(noise, *target)
    r = covariance(*target, 12)
    error = np.linalg.norm(rawcov(test)-r)/np.linalg.norm(r)
    print('power model/test', r[0].real, rawcov(test)[0].real, 'relative error', error)
    assert error < .06
    for order in (12, 32):
        for load in (.001, 0.):
            W = whitener(target, order, load)
            expected = prediction(target, W)
            measured = rms(apply(test, W)[:, order:])
            print(order, load, 'RMS expected/test, FIR norm',
                  np.round([expected, measured, np.linalg.norm(W[-1])], 7).tolist(), flush=True)
            assert abs(measured-expected) < .015


if __name__ == '__main__':
    noise = generate(range(5180017, 5180025))
    for t in (last, other):
        audit(noise, lock(t, 7, *capture(t, 7)))
