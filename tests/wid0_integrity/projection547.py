# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline diagnosis of the 5464003 width-two miss and 5464002 control.
Hold preamble lag, carrier from preceding word, waveform and noise fixed.
References and clean signals are used only for counterfactual diagnostics.
"""
from dataclasses import dataclass
from functools import lru_cache

from missing546 import (pairs, models, replay, prepare, generate, sample, scores,
                        paths, np, patch, reference, bits, margins, digits, bank)
from bitrisk546 import times, whitening
from list514 import outputs


@dataclass
class Clip:
    p: object
    z: object
    freq: float
    rotation: np.ndarray
    y: np.ndarray
    clean: np.ndarray
    mean: np.ndarray
    delta: np.ndarray
    truth: int
    rivals: list


def winner(q):
    words, _, value = paths(q, 2)
    order = np.argsort(-value)
    return [int(w) for w in words[order[:2]] @ (1 << np.arange(40))]


def clips():
    prepare()
    for p in pairs():
        if p.seed not in (5350501, 5410501):
            continue
        assert p.block == 4
        draw = {5350501: 5464002, 5410501: 5464003}[p.seed]
        _, _, sd, grids, f, t = replay(p)
        z, observed, freq = next(models(p))
        rot = observed / p.z.y[1]
        np.testing.assert_allclose(abs(rot), 1, atol=1e-11, rtol=0)
        noise = sd * 10**.1 * sample(generate([draw])[1][0], f, t[1])
        clean = grids[0, 1] * rot
        y = clean + noise * rot
        with patch('bitrisk546.whitening', lambda n, *args: np.eye(n)):
            raw = winner(scores(p, z, y, freq, None))
        weighted = winner(scores(p, z, y, freq, None))
        truth = reference(p.seed, p.block)
        errors = [int(w ^ truth).bit_count() for w in (raw[0], weighted[0])]
        assert errors == ([10, 0] if draw == 5464002 else [26, 17])
        rivals = [next(w for w in arm if w != truth) for arm in (raw, weighted)]
        _, changes, _, original, _, _ = bank(p.seed, p.block, truth, rivals[0],
                                             t[1, 0], f, len(y))
        np.testing.assert_allclose(original * rot, clean, atol=1e-8, rtol=0)
        change = changes.reshape(40, 4, -1) * rot
        mean = clean + change.mean(1).sum(0)
        delta = change - change.mean(1, keepdims=True)
        target = digits(bits(truth)[None])[0]
        predicted = mean + delta[np.arange(40), target].sum(0)
        np.testing.assert_allclose(predicted, clean, atol=1e-9, rtol=0)
        print(draw, 'lag, Hz', z.lag, freq, 'errors', errors, flush=True)
        yield Clip(p, z, freq, rot, y, clean, mean, delta, truth, rivals)


def rank_word(q, truth, limit=10000):
    """Count strictly better closed paths using an exact suffix upper bound."""
    a, b, c, d = q.T
    ll = np.stack([np.maximum(a,b)-np.maximum(c,d),
                   np.maximum(a,c)-np.maximum(b,d)], axis=1)
    ll = ll.ravel()[np.arange(80)*11 % 80].reshape(40, 2)
    reg = 2*np.arange(64)[:, None] + np.arange(2)
    out = 1 - 2*np.stack(outputs(reg), axis=2)
    dest = reg % 64
    metric = np.einsum('sbk,tk->tsb', out, ll)
    word = bits(truth)
    start = int(word[-6:] @ (1 << np.arange(5, -1, -1)))
    state = start
    target = 0.
    for m, bit in zip(metric, word):
        target += m[state, bit]
        state = dest[state, bit]
    assert state == start
    suffix = [np.where(np.eye(64), 0., -np.inf)]
    for m in reversed(metric):
        suffix.append((suffix[-1][:, dest] + m).max(axis=2))
    frontier = [(s, s, 0, 0.) for s in range(64)]
    count = 0
    while frontier:
        s, cur, j, score = frontier.pop()
        if score + suffix[40-j][s, cur] <= target + 1e-8:
            continue
        if j == 40:
            assert cur == s
            count += 1
            if count >= limit:
                return limit + 1
            continue
        for bit in (0, 1):
            frontier.append((s, dest[cur, bit], j+1, score+metric[j, cur, bit]))
    return count + 1


def summarize(clip, q):
    words = [clip.truth, *clip.rivals]
    labels = digits(np.stack([bits(w) for w in words]))
    values = q[np.arange(40), labels].sum(1)
    a, b, c, d = q.T
    high = np.maximum(a,b)-np.maximum(c,d)
    low = np.maximum(a,c)-np.maximum(b,d)
    metric = ((1-2*(labels//2))*high + (1-2*(labels%2))*low).sum(1)
    gaps = margins(q, bits(clip.truth))
    rank = rank_word(q, clip.truth)
    errors = (winner(q)[0] ^ clip.truth).bit_count()
    assert (rank == 1) == (errors == 0) == (gaps[-1] > 0)
    # Cross-check small global ranks against a separately enumerated
    # top list. Width >= rank guarantees inclusion within the start.
    if rank <= 8:
        words, _, v = paths(q, 8)
        pos = np.flatnonzero((words @ (1 << np.arange(40))) == clip.truth)
        np.testing.assert_allclose(v[pos.item()], metric[0], atol=1e-8, rtol=0)
        assert (v > metric[0]+1e-8).sum() == rank-1
    return [rank, errors, int((gaps[:40] > 1e-8).sum()),
            *np.round(metric[0]-metric[1:], 3).tolist(),
            *np.round(values[0]-values[1:], 3).tolist()]


def components(z):
    avg = z.bank.mean(1)
    return avg.sum(0).T, (z.bank - avg[:, None]).transpose(0, 1, 3, 2)


def project(clip, degree):
    # Minimize expected squared waveform error for independent uniform
    # digits. Zero-mean contributions from distinct digits are orthogonal
    # in expectation. Each of the four alternatives has weight 1/4.
    mean, delta = components(clip.z)
    basis = np.polynomial.legendre.legvander(times(clip.z), degree)
    gram = mean.conj()[:, :, None] * mean[:, None, :]
    gram += np.einsum('ijdp,ijdq->dpq', delta.conj(), delta) / 4
    rhs = mean.conj() * clip.mean[:, None]
    rhs += np.einsum('ijdp,ijd->dp', delta.conj(), clip.delta) / 4
    a = np.einsum('npq,ni,nj->piqj', gram, basis, basis).reshape(2*len(basis.T), -1)
    b = (rhs.T @ basis).ravel()
    assert np.linalg.cond(a) < 1e6
    gain = basis @ np.linalg.solve(a, b).reshape(2, -1).T
    return gain


def observed_fit(clip, degree, weighted, training, fixed=None):
    z = clip.z
    k = np.arange(len(clip.y)) + z.start
    basis = np.polynomial.legendre.legvander(times(z), degree)
    avg, delta = components(z)
    a = (avg[:, :, None] * basis[:, None, :]).reshape(len(k), -1)
    @lru_cache(None)
    def transform(n):
        return whitening(n, clip.freq, .001) if weighted else np.eye(n)
    def spans(mask):
        idx = np.flatnonzero(mask)
        return np.split(idx, np.flatnonzero(np.diff(k[idx]//64) != 0)+1)
    q = np.zeros((40, 4))
    gains = np.zeros_like(avg)
    for j in range(40):
        test = np.flatnonzero(k//64 == j)
        use = (k < 64*j-z.guard) | (k >= 64*(j+1)+z.guard)
        data = np.column_stack([a, training, clip.y])
        block = np.vstack([transform(len(idx)) @ data[idx] for idx in spans(use)])
        coeff, err, rank, _ = np.linalg.lstsq(block[:, :-2], block[:, -2:], rcond=None)
        assert rank == a.shape[1]
        # Always freeze the score scale from the noisy receiver fit.
        variance = err[1]/(len(block)-rank)
        gain = (basis[test] @ coeff[:, 0].reshape(2, -1).T
                if fixed is None else fixed[test])
        gains[test] = gain
        predictions = ((avg[test] + delta[j][:, test])*gain).sum(2)
        residual = clip.y[test] - predictions
        q[j] = -(abs(transform(len(test)) @ residual.T)**2).sum(0)/variance
    return q, gains


def residuals(clip, gains):
    avg, delta = components(clip.z)
    def ratio(model, target):
        return float(100 * np.linalg.norm(model-target)**2 / np.linalg.norm(target)**2)
    return [round(ratio((avg*gains).sum(1), clip.mean), 4),
            round(ratio(np.einsum('ijtp,tp->ijt', delta, gains), clip.delta), 4)]


def run():
    for clip in clips():
        for degree in (0, 1, 2):
            oracle = project(clip, degree)
            for weighted in (False, True):
                for name, train in [('projection', clip.mean), ('mean', clip.mean),
                                    ('clean', clip.clean), ('noisy', clip.y)]:
                    q, gain = observed_fit(clip, degree, weighted, train,
                                           oracle if name=='projection' else None)
                    if name == 'noisy' and degree == 1:
                        with patch('bitrisk546.whitening', whitening if weighted else
                                   lambda n, *args: np.eye(n)):
                            original = scores(clip.p, clip.z, clip.y, clip.freq, None)
                        np.testing.assert_allclose(q, original, atol=1e-8, rtol=0)
                    print(degree, int(weighted), name, residuals(clip, gain),
                          summarize(clip, q), flush=True)


if __name__ == '__main__':
    run()
