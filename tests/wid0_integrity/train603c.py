# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline attribution only. Freeze the native observations before scoring labels."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from list514 import digits, outputs
import ramp603b as ramp
from train516 import rake

TRACE = r'''
        if (bi595 == 1 && nsym == 40 && std::getenv("SINDRI_TRAIN603")) {
            for (int i=0; i<40; ++i) {
                std::fprintf(stderr,"C603 %d %d %d %.17g %.17g %.17g %.17g",
                    i, NF, 2*interleaved[2*i]+interleaved[2*i+1],
                    blk[2*i],blk[2*i+1],rescored[2*i],rescored[2*i+1]);
                for (int o=0; o<NF; ++o) {
                    std::fprintf(stderr," %d",int(used[i][o]));
                    for (int d=0; d<4; ++d) {
                        const auto z=corr[i][4*o+d];
                        std::fprintf(stderr," %.17g %.17g",z.real(),z.imag());
                    }
                }
                std::fputc('\n',stderr);
            }
        }
'''


def instrument(out):
    src = out/'source'
    f = src/'m110d/appd_walsh.h'
    marker = '        const auto middle595=refined;'
    s = f.read_text()
    assert s.count(marker) == 1 and TRACE not in s
    f.write_text(s.replace(marker, TRACE+marker))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                    '-DM110D_WALSH_FING_THR=2.0', '-I'+str(src), src/'probe.cpp',
                    '-o', out/'train'], check=True)


def capture(out, work, y):
    wave = work/'wave'
    y.tofile(wave)
    tr = ramp.invoke(out/'train', wave, SINDRI_CARRY595='1', SINDRI_CARRY_FRESH595='1',
                     SINDRI_REC603='1', SINDRI_TRAIN603='1')
    assert tr.stdout == ramp.invoke(out/'plain', wave).stdout
    got = ramp.timing.b.parse_result(tr.stdout)
    assert got[:5] == [1, 1, 1, 240, 7] and 'Q603 1 ' not in tr.stderr
    stages = ramp.timing.prev.parse(tr.stderr)[2][1]['bits']
    words = np.array([list(s) for s in stages], dtype=int)
    delivered = np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]), dtype=np.uint8))
    np.testing.assert_array_equal(delivered[40:80], words[2])
    lines = [l.split()[1:] for l in tr.stderr.splitlines() if l.startswith('C603 ')]
    m = np.array(lines, dtype=float)
    assert np.array_equal(m[:, 0], np.arange(40)) and np.isfinite(m).all()
    bank = m[:, 7:].reshape(40, -1, 9)
    assert np.all(m[:, 1] == bank.shape[1])
    corr = bank[:, :, 1::2]+1j*bank[:, :, 2::2]
    return dict(words=words, delivered=delivered, train=m[:, 2].astype(int),
                soft=m[:, 3:7].reshape(40, 2, 2).transpose(1, 0, 2).reshape(2, 80),
                corr=corr, used=bank[:, :, 0].astype(bool))


def collect(out):
    for seed in ramp.HELD:
        with TemporaryDirectory(dir=out) as temp:
            work = Path(temp)
            bits, base, noise, start = ramp.fixture(out, work, seed)
            cubic = ramp.timing.render(base, start, 'drift-')
            spectral, _ = ramp.fourier(base, ramp.delay(len(base), start, -1))
            data = [capture(out, work, x+noise) for x in (base, cubic, spectral)]
            tx = ramp.invoke(out/'probe', 'tx', work/'bits', work/'recheck', SINDRI_TX599='1')
            assert (work/'direct').read_bytes() == (work/'recheck').read_bytes()
            labels, = [s.split()[2] for s in tx.stderr.splitlines() if s.startswith('TX599 1 ')]
            known = np.array(list(labels), dtype=int)
            np.testing.assert_array_equal(known, encode(bits[40:80]))
            for arm, record in zip(('base', 'cubic', 'fourier'), data, strict=True):
                np.savez_compressed(out/f'{seed}-{arm}.npz', bits=bits, known=known, **record)


def encode(word):
    return digits(np.roll(word.astype(int), -6)[None, :])[0]


def closed(soft):
    """Maximize the rate-1/2 metric for each of the 64 closed starts."""
    state = np.arange(64)
    lo = state >> 1
    hi = lo+32
    a, b = outputs(2*np.stack((lo, hi))+(state & 1))
    scores = np.full((64, 64), -np.inf)
    np.fill_diagonal(scores, 0.)
    paths = np.zeros((64, 64), dtype=np.int64)
    for j, (x, y) in enumerate(soft[np.arange(80)*11 % 80].reshape(40, 2)):
        left, right = scores[:, [lo, hi]].transpose(1, 0, 2)
        p, q = (1-2*a)*x, (1-2*b)*y
        left, right = left+p[0]+q[0], right+p[1]+q[1]
        paths = np.where(left >= right, paths[:, lo], paths[:, hi]) | ((state & 1) << j)
        scores = np.maximum(left, right)
    k = scores.diagonal().argmax()
    return np.roll((paths[k, k] >> np.arange(40)) & 1, 6)


def ablate(z):
    """Force one offset into all 40 fits. This uses no new observations."""
    target = z['bits'][40:80]
    errors = []
    for offset in (0, -1, 1, -2, 2):
        used = z['used'].copy()
        assert used.shape == (40, 15) and used[:, 7].all()
        used[:, 7+offset] = True
        errors.append(int((closed(rake(z['corr'], used, z['train'])) != target).sum()))
    return errors


def swaps(out):
    for seed in ramp.HELD:
        with np.load(out/f'{seed}-base.npz') as base:
            print(seed, 'base', ablate(base))
            for arm in ('cubic', 'fourier'):
                with np.load(out/f'{seed}-{arm}.npz') as moved:
                    np.testing.assert_array_equal(moved['bits'], base['bits'])
                    target = moved['bits'][40:80]
                    panel = []
                    for labels in (moved['train'], moved['known']):
                        for obs in (base, moved):
                            for masks in (base, moved):
                                soft = rake(obs['corr'], masks['used'], labels)
                                panel.append(int((closed(soft) != target).sum()))
                    print(seed, arm, 'mask differences', (moved['used'] != base['used']).sum(),
                          'cross', panel, 'forced', ablate(moved))


def audit(out):
    distance = abs(np.arange(40)[:, None]-np.arange(40))
    neighbors = (distance > 0) & (distance <= 8)
    assert neighbors.sum() == 568
    print('seed arm word-errors train windows links sign-errors fixes harms oracle-sign oracle-word replay-diff')
    for seed in ramp.HELD:
        for arm in ('base', 'cubic', 'fourier'):
            with np.load(out/f'{seed}-{arm}.npz') as z:
                target = z['bits'][40:80]
                words, train, known = z['words'], z['train'], z['known']
                corr, used = z['corr'], z['used']
                first, second = z['soft']
                np.testing.assert_array_equal(encode(words[0]), train)
                np.testing.assert_array_equal(encode(target), known)
                np.testing.assert_array_equal(closed(second), words[1])
                replay = rake(corr, used, train)
                delta = np.max(abs(replay-second))
                assert delta < 1e-10
                np.testing.assert_array_equal(closed(replay), words[1])
                errors = (words != target).sum(axis=1).tolist()
                expected = [0, 0, 0]
                if seed == 29120102 and arm != 'base':
                    expected = [22, 15, 15]
                elif seed == 29120101 and arm == 'cubic':
                    expected = [26, 0, 0]
                assert errors == expected and (z['delivered'] != z['bits']).sum() == errors[2]
                bad = train != known
                affected = neighbors & bad
                oracle = rake(corr, used, known)
                assert np.array_equal(oracle.reshape(40, 2)[~affected.any(axis=1)],
                                      replay.reshape(40, 2)[~affected.any(axis=1)])
                ref = np.column_stack((known >> 1, known & 1)).ravel()
                assert np.all(np.array([first, second, oracle]) != 0)
                e, f, g = (np.array([first, second, oracle]) < 0) != ref
                print(seed, arm, errors, bad.sum(), affected.any(axis=1).sum(), affected.sum(),
                      [int(e.sum()), int(f.sum())], (e & ~f).sum(), (~e & f).sum(), g.sum(),
                      (closed(oracle) != target).sum(), '%.3g' % delta)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--cached', action='store_true')
    args = parser.parse_args()
    out = args.out.resolve()
    if not args.cached:
        out.mkdir()
        ramp.build(Path(__file__).resolve().parents[2], out)
        instrument(out)
        collect(out)
    audit(out)
    swaps(out)
