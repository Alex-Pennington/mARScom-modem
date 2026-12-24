# SPDX-License-Identifier: GPL-3.0-or-later
"""Model the receive pulse before derotation. Candidate set, time
predictions and gain basis fixed. Analyze synthetic noise and truth
only after scoring all original candidates in the shortlist."""
from pad518 import root, np, subprocess, lru_cache, response, extended, whitener, apply
from factor518 import targets, controls, capture, shift, offsets, inputs, lock, rank, words, modes


@lru_cache(maxsize=1)
def excitation():
    stream = subprocess.check_output([root/'pulse'])
    taps = np.frombuffer(stream, 'f8', 65)
    chips = np.frombuffer(stream, 'c16', offset=65*8).reshape(160, 32)
    x = np.zeros((160, 8192), complex)
    x[np.arange(160)[:, None], 128*(np.arange(160)//4)[:, None]+4*np.arange(32)] = chips
    return np.fft.fft(x), taps


def transfer(v, target, offset=True, interpolate=True):
    F, taps = excitation()
    position, carrier = target
    alpha = position % 1 if interpolate else 0.
    f = np.fft.fftfreq(F.shape[1], 1/9600.)
    delay = -np.angle(response(.5)/response(-.5))/(2*np.pi)
    H = response(f)/response(0.)*np.exp(2j*np.pi*f*delay)
    H[f+1725 <= 0] = 0
    receiver = carrier if offset else 0.
    def pulse(hz):
        t = np.arange(-32, 33)
        return np.fft.fft(taps*np.exp(-2j*np.pi*hz*t/9600), len(f))*np.exp(2j*np.pi*f*32/9600)
    w = 2j*np.pi*(f+receiver)/9600
    linear = ((1-alpha)+alpha*np.exp(w))*np.exp(-alpha*w)
    G = H*pulse(0)*pulse(receiver)*linear
    def bank(k):
        x = np.fft.ifft(F*(G*np.exp(2j*np.pi*f*k/9600)))
        return x[:, 2*v.skip:2*(v.skip+v.count):2]
    return bank


def audit(t, i):
    z, adj = capture(t, i)
    v = inputs(z)
    target = lock(t, i, z, adj)
    bank = shift(v)
    W = whitener(target, 12, 0.)
    variants = [bank, extended(v), transfer(v, target, False, False),
                transfer(v, target, True, False), transfer(v, target)]
    for k in offsets(v, adj, bank)[1:]:
        A = bank(k)
        s, _, penalty = rank(v, A, lambda x: x)
        order = np.argsort(-s)[:16]
        h = words(z)[np.r_[order, z.N]]
        phi = modes(v)
        rows = []
        for design in variants:
            X = (h @ design(k))[:, None, :]*phi
            row = []
            for weighted in (False, True):
                D = (apply(X, W) if weighted else X).transpose(0, 2, 1)
                y, clean = apply(z.y[[1, 3]], W) if weighted else z.y[[1, 3]]
                H = D.conj().transpose(0, 2, 1)
                gram = H @ D
                gain = np.linalg.solve(gram, H @ np.stack([y, clean], axis=1))
                model = D @ gain
                mismatch = np.linalg.norm(model[-1, :, 1]-clean)**2/np.vdot(clean, clean).real
                gap = (abs(model[:, :, 0]-y)**2).sum(1)/np.vdot(y, y).real
                row += [round(float(mismatch), 6), int(z.errors[order[gap[:-1].argmin()]])]
                if design is bank and not weighted and t[2] == 5153008:
                    b = (H @ y)[..., None]
                    g = np.linalg.solve(gram+penalty*np.eye(3), b)
                    energy = np.vdot(y, y).real
                    residual = (abs((D @ g)[..., 0]-y)**2).sum(1)/energy
                    cost = penalty*(abs(g)**2).sum((1, 2))/energy
                    assert np.max(abs((1-residual-cost)[:-1]-s[order])) < 1e-10
                    print('raw rank 1 lead LS, ridge residual, penalty, total',
                          [round(float(x[1]-x[0]), 8) for x in (gap, residual, cost, residual+cost)])
            rows.append(row)
        print(t[0], t[2], i, round(float(k), 5), rows, flush=True)


if __name__ == '__main__':
    for key, block in targets+controls[:1]:
        audit(key, block)
