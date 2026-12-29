# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired WID 0 simulation controls for the three known 603 overwrites."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

import recovery603 as trace
import timing599 as timing

NATIVE = '6bac8a90f66ceb6035023f95cac16c25505a1010'
CARRIER = 2*np.pi*1800/9600
ANCHORS = {(6020104, 1): [23, 0, 19], (6020104, -1): [20, 0, 22],
           (6030102, 1): [20, 0, 23]}
HELD = (29120101, 29120102)
ENV = {k: v for k, v in os.environ.items() if not k.startswith('SINDRI_')}


def delay(n, start, sign):
    assert sign in (-1, 1)
    j = np.arange(n) - start
    rise = np.clip((j-2*128)/(24*128), 0., 1.)
    fall = np.clip((j-40*128)/(8*128), 0., 1.)
    return sign * 3.6 * (0.5-0.5*np.cos(np.pi*rise)) * (0.5+0.5*np.cos(np.pi*fall))


def fourier(x, d):
    """Evaluate the periodic analytic interpolant, with carrier rotation undone."""
    n = len(x)
    assert n % 2 == 0 and x.shape == d.shape
    spec = np.fft.rfft(x)
    spec[1:-1] *= 2
    omega = 2*np.pi*np.arange(len(spec))/n
    idx = np.flatnonzero(d)
    if not len(idx):
        return x.copy(), 0.
    k = np.rint(d[idx]).astype(int)
    r = d[idx]-k
    m = idx-k
    assert np.all((m >= 0) & (m < n)) and np.max(np.abs(r)) <= .5
    # Factor the integer shift out first. |(omega-carrier) r| < 1.
    # Taylor's integral remainder for an imaginary exponent is <= 1/19!
    # per unit coefficient. The Nyquist bin is the positive frequency.
    bound = np.abs(spec).sum()/n/math.factorial(19)
    assert bound < 1e-12
    term = spec.copy()
    z = np.zeros(len(m), dtype=complex)
    for p in range(19):
        z += r**p * np.fft.ifft(term, n=n)[m]
        term *= (-1j/(p+1))*(omega-CARRIER)
    z *= np.exp(1j*CARRIER*k)
    # Check against direct summation at edges, plateau and intermediate shifts.
    errors = []
    for a in np.linspace(0, len(idx)-1, 19, dtype=int):
        j = idx[a]
        angle = omega*(j-d[j])+CARRIER*d[j]
        errors.append(abs(z[a] - np.dot(spec, np.exp(1j*angle))/n))
    assert max(errors) < 1e-9
    y = x.copy()
    y[idx] = z.real
    return y, float(max(errors))


def build(root, out):
    src = Path('third_party/m110-modem/src/m110d')

    def git(*args):
        return subprocess.check_output(['git', '-C', root, *args], text=True).strip()

    assert git('rev-parse', 'HEAD:'+str(src)) == NATIVE
    assert not git('status', '--porcelain', '--untracked-files=all', '--', src)
    # Build a second probe against untouched headers, independently of tracing.
    (out/'plain.cpp').write_text(timing.b.CPP)
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                    '-DM110D_WALSH_FING_THR=2.0', '-I'+str((root/src).parent),
                    out/'plain.cpp', '-o', out/'plain'], check=True)
    trace.build(root, out, None)


def invoke(*args, **extra):
    return subprocess.run(args, env=ENV | extra, capture_output=True, text=True, check=True)


def target_detail(words, state, bits, called):
    """Post hoc attribution for the fresh failure and matched controls."""
    target = words[1]
    q, alt = target['q'], bool(target['alt'])
    measured, lag = map(int, state[1, 'E'][5:7])
    eligible = .25 <= q < .32 and alt
    assert (not eligible or measured) and called == (eligible and bool(lag))
    ref = ''.join(map(str, bits[40:80]))
    masks = [{i for i, (a, b) in enumerate(zip(ref, word, strict=True)) if a != b}
             for word in target['bits']]
    assert called or masks[1] == masks[2]
    return dict(q=q, alternate=alt, measured=bool(measured), lag=lag,
                repaired=len(masks[0]-masks[1]), introduced=len(masks[1]-masks[0]),
                persistent=len(masks[0] & masks[1] & masks[2]))


def receive(out, file, sample, bits):
    sample.tofile(file)
    plain = invoke(out/'plain', file)
    tr = invoke(out/'probe', file, SINDRI_CARRY595='1',
                SINDRI_CARRY_FRESH595='1', SINDRI_REC603='1')
    assert plain.stdout == tr.stdout
    got = timing.b.parse_result(plain.stdout)
    st, _, words, hashes = timing.prev.parse(tr.stderr)
    errors = [timing.prev.errors(words, bits, j) for j in range(6)] if bits is not None else None
    calls = {}
    positions = {}
    for line in tr.stderr.splitlines():
        f = line.split()
        if line.startswith('Q603 '):
            positions[f[2]] = int(f[1])
        elif line.startswith('V603 '):
            j = positions[f[1]]
            assert j not in calls and float(f[7]) >= float(f[6])
            calls[j] = f[4] != f[5]
    assert len(calls) == len(positions)
    label = 'M' if not got[2] else 'W'
    if bits is not None and got[:4] == [1, 1, 1, len(bits)]:
        assert len(got[-1])*4 == len(bits)
        decoded = np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]), dtype=np.uint8))
        by_word = (decoded != bits).reshape(6, 40).sum(axis=1).tolist()
        assert by_word == [e[-1] for e in errors]
        label = 'E' if not any(by_word) else 'W'
    row = dict(verdict=label, fields=got[:5], errors=errors,
               recovery=sorted(calls), changed=sorted(j for j in calls if calls[j]),
               trace_identity=True)
    if bits is not None and 1 in words:
        row['target'] = target_detail(words, st, bits, 1 in calls)
    return row, st.get((1, 'B')), hashes.get(1), got[-1]


def fixture(out, work, seed):
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, 240, dtype=np.uint8)
    (work/'bits').write_text(''.join(map(str, bits)))
    invoke(out/'probe', 'tx', work/'bits', work/'direct')
    x = np.fromfile(work/'direct', dtype=np.float64)
    power = np.mean(x[1920:-1920]**2)
    noise = rng.normal(0, np.sqrt(power*10**1.2), len(x))
    base = x+.55*np.r_[np.zeros(10), x[:-10]]
    start = len(x)-1920-6*5120
    return bits, base, noise, start


def experiment(out):
    with (out/'summary.jsonl').open('x') as log:
        for seed in (6020104, 6030102, *HELD):
            with TemporaryDirectory(dir=out) as temp:
                work = Path(temp)
                bits, base, noise, start = fixture(out, work, seed)

                def observe(arm, y, sign=0, **meta):
                    truth = None if arm == 'null' else bits
                    row, state, fingerprint, data = receive(out, work/'wave', y, truth)
                    if sign:
                        row['same_entry'] = None if state is None or entry is None else state == entry
                        row['new_input'] = None if fingerprint is None or ref is None else fingerprint != ref
                        if arm == 'fourier':
                            row['same_delivery'] = (row['fields'][:4], data) == cubic_delivery
                    row.update(seed=seed, arm=arm, sign=sign, held=seed in HELD, **meta)
                    print(json.dumps(row), file=log, flush=True)
                    print(seed, sign, arm, row['verdict'], row['fields'][3],
                          row['errors'][1] if row['errors'] else None, row['changed'],
                          row.get('same_delivery'), flush=True)
                    return state, fingerprint, (row['fields'][:4], data), row

                entry, ref, _, _ = observe('base', base+noise)
                observe('cleaner', base+noise*10**(-6/20))
                observe('null', noise)
                for sign in (1, -1):
                    if seed not in HELD and (seed, sign) not in ANCHORS:
                        continue
                    d = delay(len(base), start, sign)
                    cubic = timing.render(base, start, 'drift+' if sign > 0 else 'drift-')
                    spectral, error = fourier(base, d)
                    diff = cubic-spectral
                    residual = base+diff
                    for signal in (cubic, spectral, residual):
                        assert np.array_equal(signal[d == 0], base[d == 0])
                    ratio = np.linalg.norm(diff[d != 0])/np.linalg.norm(spectral[d != 0])
                    _, _, cubic_delivery, row = observe('cubic', cubic+noise, sign)
                    if seed not in HELD:
                        assert row['fields'][:4] == [1, 1, 1, 240]
                        assert row['errors'][1] == ANCHORS[seed, sign] and row['changed'] == [1]
                    observe('fourier', spectral+noise, sign,
                            relative_rms=float(ratio), direct_error=error)
                    observe('residual', residual+noise, sign)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run with assertions enabled')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    build(args.root.resolve(), out)
    experiment(out)
