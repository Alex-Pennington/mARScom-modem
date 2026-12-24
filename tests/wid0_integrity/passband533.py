# SPDX-License-Identifier: GPL-3.0-or-later
"""Preamble-only matched comparison on private WID 0 traces.
Every parameter after receiver lock is selected on the training complement.
The actual channel edges are used only in the labelled diagnostic arm.
"""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import butter, sosfilt

from fit524 import basis

ROOT = Path('trace529')
BANDS = (None, (300, 2700), (450, 2550), (300, 2350))
CASES = (5310209, 5302207, 5311203, 5320602, 5320603, 5321201, 5321202, 5321203, 5321204)
CHECKS = (5310204, 5320606, 4806902, 5270602)
LAGS = np.r_[-31:-7, 8:32]
TIMING = np.arange(-4, 5)/4
FS = 9600


@dataclass
class Preamble:
    chips: np.ndarray
    signal: np.ndarray
    frequency: float
    edges: tuple
    delay: int


def read(seed, filename=None, edges=None):
    folder = ROOT/str(seed)
    spec, _, _, digest, _ = json.loads((folder/'receiver').read_text())
    if filename is None:
        assert digest == (folder/'ready').read_text() == sha256((folder/'audio').read_bytes()).hexdigest()
        filename = folder/f'{seed}.pre'
        if not filename.exists():
            filename = Path('delay531')/f'{seed}.pre'
            assert filename.with_suffix('.ok').read_text() == digest
    data = np.fromfile(filename)
    m, n, sps, freq, rate, lag = data[:6]
    assert n == 288 and sps == 4 and m >= 1
    chips = data[71:647].view(complex)
    y = data[647:].reshape(int(m), 2305)[:, 1:].copy().view(complex).T
    return Preamble(chips, y, freq, tuple(spec[6:8]) if edges is None else edges, int(lag))


def sections(edges):
    return np.vstack([butter(8, edge, btype=kind, fs=FS, output='sos')
                      for edge, kind in zip(edges, ('highpass', 'lowpass'))])


def pulse(edges, freq):
    # Same unit-energy SRRC at each end as the native front end. The
    # frequency shift precedes the audio filter and follows TX shaping.
    t = np.arange(-32,33)/4
    b = .35
    h = np.ones_like(t)*(1-b+4*b/np.pi)
    u = t[t != 0]
    h[t != 0] = (np.sin(np.pi*(1-b)*u)+4*b*u*np.cos(np.pi*(1+b)*u))/(np.pi*u*(1-(4*b*u)**2))
    h /= np.linalg.norm(h)
    if edges is None:
        return np.convolve(h,h), 64
    t = np.arange(321)-32
    tx = np.pad(h,(0,256))*np.exp(2j*np.pi*(1800+freq)*t/FS)
    bb = sosfilt(sections(edges),tx)*np.exp(-2j*np.pi*(1800+freq)*t/FS)
    rx = h*np.exp(-2j*np.pi*freq*np.arange(-32,33)/FS)
    response = np.convolve(bb,rx)
    return response, int(abs(response).argmax())


def templates(record, edges, samples, timings=TIMING):
    response, peak = pulse(edges,record.frequency)
    impulses = np.zeros(4*len(record.chips), complex)
    impulses[::4] = record.chips
    v = np.convolve(impulses,response)
    interpolator = CubicSpline(np.arange(len(v))-peak,v)
    grid = samples[None,:]-timings[:,None]
    # Evaluate one spline per timing and reuse integer translations.
    extended = interpolator(np.arange(samples[0]-31,samples[-1]+32)[None,:]-timings[:,None])
    direct = interpolator(grid)
    echoes = np.stack([extended[:,31-d:31-d+len(samples)] for d in LAGS])
    return direct,echoes


def fit_fold(y, direct, echoes, train, test):
    # Eliminate the direct column first. The remaining rank-one projection
    # gives training improvement for every signed echo and timing.
    a = direct[:,train]
    b = echoes[:,:,train]
    z = y[train]
    energy = (abs(a)**2).sum(1)
    proj = a.conj() @ z
    base = abs(proj)**2 / energy[:,None]
    cross = np.einsum('tk,dtk->dt', a.conj(), b)
    orth = (abs(b)**2).sum(2) - abs(cross)**2 / energy
    assert np.min(orth) > 1e-10
    residual = b.conj() @ z - (cross.conj()/energy)[:,:,None]*proj
    scores = base[None,:,:] + abs(residual)**2/orth[:,:,None]
    best = scores.max(1).sum(1).argmax()

    def report(values, index):
        clocks = values.argmax(0)
        fitted = 0.
        held = 0.
        for j,c in enumerate(clocks):
            x = direct[c,:,None] if index is None else np.column_stack((direct[c],echoes[index,c]))
            coef = np.linalg.lstsq(x[train], z[:,j],rcond=None)[0]
            fitted += np.linalg.norm(x[train] @ coef)**2
            held += np.linalg.norm(y[test,j]-x[test] @ coef)**2
        np.testing.assert_allclose(fitted, values.max(0).sum(), rtol=1e-10, atol=1e-10)
        return fitted, held, 0 if index is None else int(LAGS[index])
    return report(base, None),report(scores[best],best)


def evaluate(record, bands=BANDS, trim=104, timings=TIMING):
    samples = np.arange(trim,len(record.signal)-trim)
    y = record.signal[samples]
    scale = 1000/np.linalg.norm(y)**2
    result = {}
    for band in bands:
        direct, echoes = templates(record,band,samples,timings)
        result[band] = []
        for test in np.split(np.arange(len(y)),4):
            train = (np.arange(len(y)) < test[0]-32) | (np.arange(len(y)) > test[-1]+32)
            result[band].append(fit_fold(y,direct,echoes,train,test))
    def summarize(options):
        losses, lags, choices = [], [], []
        for quarter in range(4):
            winners = [max(options,key=lambda f:result[f][quarter][arm][0]) for arm in [0,1]]
            single,dual = [result[f][quarter][arm] for arm,f in enumerate(winners)]
            losses.append([single[1]*scale,dual[1]*scale])
            lags.append(dual[2])
            choices.append([BANDS.index(f) for f in winners])
        losses = np.array(losses)
        gain = losses[:,0]-losses[:,1]
        return dict(lags=lags, choices=choices, loss=losses.tolist(), gain=gain.tolist(),
                    accepted=lags[0] if len(set(lags))==1 and min(gain)>0 else 0)
    selected = summarize(bands)
    return {'nominal':summarize([None]),'known':summarize([record.edges]),'blind':selected}


def show(seed, results):
    for name,r in results.items():
        print(seed,name,r['lags'],np.round(r['gain'],3),r['accepted'],
              ''.join(str(i) for pair in r['choices'] for i in pair),flush=True)


def validate():
    record = read(5310209)
    samples,one,two = basis(record.chips,-10)
    a,b = templates(record,None,samples)
    np.testing.assert_allclose(a,one[0,:,:,0],atol=1e-11,rtol=0)
    np.testing.assert_allclose(b[list(LAGS).index(-10)],two[4,:,:,1],atol=1e-11,rtol=0)


if __name__ == '__main__':
    validate()
    for seed in CASES+CHECKS:
        record = read(seed)
        results = evaluate(record)
        show(seed,results)
        print(json.dumps([seed,results],allow_nan=False),flush=True)
