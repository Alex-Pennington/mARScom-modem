# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-predict a linear sweep. Never run or modify a decoder."""
from collections import Counter
import numpy as np

from cw01_stock import check
from cw62_audio import rank

FS = 9600
SIZE = 5120
NFFT = 16384
# Only middle samples. Between neighboring groups there are 64 unused samples.
CENTERS = np.arange(SIZE).reshape(40, 128)[:, 32:96]
FOLDS = tuple(CENTERS[j::2].ravel() for j in range(2))
SLOPES = np.arange(-128, 129, 4)
EPS = 1e-12


def design(t, hz, slope):
    angle = 2*np.pi*(hz*t + .5*slope*t*t)
    return np.column_stack((np.cos(angle), np.sin(angle)))


def fit(index, signal):
    """Select frequency, slope and quadratures from just the training samples."""
    check(signal.shape == index.shape and np.isfinite(signal).all(), 'fit input')
    energy = signal @ signal
    if not energy:
        return 1800., 0., np.zeros(2), 0.
    t = (index-SIZE/2)/FS
    lo, hi = int(np.ceil(300*NFFT/FS)), int(2700*NFFT/FS)+1
    best = (-1., 0., 0.)
    work = np.zeros(SIZE, dtype=complex)
    for slope in SLOPES:
        work[index] = signal*np.exp(-1j*np.pi*slope*t*t)
        power = abs(np.fft.fft(work, NFFT)[lo:hi])**2
        k = int(power.argmax())
        if power[k] > best[0]:
            best = power[k], (lo+k)*FS/NFFT, float(slope)
    _, hz, slope = best
    for _ in range(4):
        a = design(t, hz, slope)
        coef = np.linalg.lstsq(a, signal, rcond=None)[0]
        derivative = 2*np.pi*(a[:, 0]*coef[1]-a[:, 1]*coef[0])
        jac = np.column_stack((a, derivative*t, derivative*.5*t*t))
        step = np.linalg.lstsq(jac, signal-a@coef, rcond=None)[0]
        hz = float(np.clip(hz+step[2], 300, 2700))
        slope = float(np.clip(slope+step[3], -128, 128))
    a = design(t, hz, slope)
    coef = np.linalg.lstsq(a, signal, rcond=None)[0]
    residual = signal-a@coef
    return hz, slope, coef, float(1-(residual@residual)/energy)


def predict(word, target):
    """The returned wave has no dependence on target or guard sample values."""
    check(word.shape == (SIZE,) and target in (0, 1), 'target')
    training = FOLDS[1-target]
    hz, slope, coef, fraction = fit(training, word[training])
    active = fraction >= .25
    matrix = design((FOLDS[target]-SIZE/2)/FS, hz, slope)
    return active, (hz, slope, fraction), matrix, (matrix@coef if active else np.zeros(len(matrix)))


def subtract(x, start):
    out = x.copy()
    check(start >= 0 and start+2*SIZE <= len(x), 'word two outside')
    results = []
    for target in (0, 1):
        # Use original input for both fits, even on the return direction.
        record = predict(x[start+SIZE:start+2*SIZE], target)
        out[start+SIZE+FOLDS[target]] -= record[-1]
        results.append(record)
    return out, results


def phase_error(matrix, wave, truth):
    """Circular phase error per held-out symbol and normalized RMS waveform error."""
    # Project the independent reference and prediction on identical local quadratures.
    check(truth.shape == wave.shape == (1280,) and np.linalg.norm(truth) > 0, 'reference')
    phase = []
    for a, b, c in zip(matrix.reshape(20, 64, 2), wave.reshape(20, 64), truth.reshape(20, 64)):
        pred, ref = np.linalg.lstsq(a, np.column_stack((b, c)), rcond=None)[0].T
        check(min(np.linalg.norm(pred), np.linalg.norm(ref)) > 0, 'undefined phase')
        phase.append(np.arctan2(pred[0]*ref[1]-pred[1]*ref[0], pred@ref))
    return (float(np.degrees(np.sqrt(np.mean(np.square(phase))))),
            float(np.linalg.norm(wave-truth)/np.linalg.norm(truth)))


def preferences(result, msg):
    payload, _, _, alternatives, flips = result
    exact = payload == msg
    truth = int.from_bytes(msg[5:10], 'big')
    t = Counter(exact=int(exact))
    if exact:
        t.update(flips=len(flips), false_flips=sum(min(d) > EPS for d in flips),
                 native_wins=sum(max(d) < -EPS for d in flips))
    for label, (word, delta) in alternatives.items():
        t['false_actual'] += int(min(delta) > EPS and word != truth)
        if label == 'local' and not exact and word == truth:
            t['exposed'] += 1
            t['supported'] += int(min(delta) > EPS)
    return t


def evaluate(lines, x, basis, pulse):
    """Blind measurement. No case label, truth, reference sweep or corrected bits."""
    stock = lines[2].split()
    if stock[8:10] != ['17', '1'] or float(stock[15]) < 0:
        return None
    start = round(float(stock[15]))
    filtered, fits = subtract(x, start)
    ranks = []
    if stock[10] == '1':
        ranks = [rank(lines, wave, basis, pulse) for wave in (x, filtered)]
        check(ranks[0][:3] == ranks[1][:3], 'changed native or carrier')
    return start, fits, ranks


def summarize(result, label, msg, reference):
    t = Counter(inputs=1)
    if result is None:
        t['unavailable'] += 1
        return t
    start, fits, ranks = result
    swept = reference is not None
    for j, (active, params, matrix, wave) in enumerate(fits):
        errors = ()
        if swept:
            t['swept_folds'] += 1
            if active:
                truth = reference[start+SIZE+FOLDS[j]]
                errors = phase_error(matrix, wave, truth)
                t['accurate'] += int(errors[0] <= 30 and errors[1] <= .5)
        else:
            t['bypass_folds'] += 1
            t['spurious'] += int(active)
        print('fit', label, j, *(round(v, 7) for v in params+errors), flush=True)
    for tag, r in zip(('raw', 'corrected'), ranks):
        metrics = preferences(r, msg)
        detail = {k: tuple(round(u, 8) for u in v[1]) for k, v in r[3].items()}
        print('score', label, tag, r[2], dict(metrics), detail, flush=True)
        t.update({tag+'_'+k: v for k, v in metrics.items()})
    return t
