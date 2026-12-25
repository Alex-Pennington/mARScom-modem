# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic oracle for 5420505 B1. Never use these values in the receiver.
Compare the same 3,822 proposals at exact fixed channel and normalization.
Recenter the four symbol templates about their mean for list generation.
Check new additive draws with the same channel, payload and receiver lock.
"""
from pathlib import Path
import subprocess
from channel538 import bank, design, build, np
from lock538 import WORK, MAIN, compile_probe
from lock538 import recover, correlate, sample
from evidence539 import observations
from missing542 import receiver, reference, shifted, project532, paths
from timing541 import root, json

S, I = 5420505, 1


def generate(seeds):
    # The 472-bit test exceeds the earlier 64k noise buffer.
    out = Path('channel542')
    out.mkdir(exist_ok=True, mode=0o700)
    length = 96000
    src = (WORK/'bench.cpp').read_text().split('namespace {', 1)[0]+MAIN.replace('64000', str(length))
    if not (out/'probe').exists():
        (out/'bench.cpp').write_text(src)
        for sub in ('channel', 'm110d'):
            if not (out/sub).exists():
                (out/sub).symlink_to((WORK/sub).resolve(), target_is_directory=True)
        compile_probe(out)
    assert (out/'bench.cpp').read_text() == src
    data = subprocess.check_output([out/'probe', *map(str, seeds)])
    rows = np.frombuffer(data, 'f8').reshape(len(seeds), 3*length)
    return rows[:, :length], np.ascontiguousarray(rows[:, length:]).view('c16')


def exact_bank(z, truth, rival, freq):
    p = root/str(S)
    _, _, seed, _, _ = json.loads((p/'receiver').read_text())
    _, _, clean = observations(S, I, z, (truth, rival))
    noise = z.y[1]-clean
    raw, baseband = generate([seed, *range(5422001, 5422009)])
    pattern = np.zeros(2*len(noise)-1)
    pattern[::2] = abs(noise)**2-np.mean(abs(noise)**2)
    start = correlate(abs(baseband[0])**2, pattern, mode='valid').argmax()
    pos, f = recover(baseband[0], noise, start)
    assert abs(f-freq) < 1e-7
    full, grid, y, signal, sd, white = bank(S, I, truth, rival, pos, f, len(noise))
    np.testing.assert_allclose(signal, clean, rtol=0, atol=1e-9)
    np.testing.assert_allclose(y, z.y[1], rtol=0, atol=1e-8)
    n = len(white)
    assert n <= raw.shape[1]
    np.testing.assert_allclose(white[:n], sd*raw[0, :n], atol=1e-11, rtol=0)
    assert full.shape[1] == n
    positions = pos+2*np.arange(len(noise))
    draws = np.array([sample(row, f, positions) for row in baseband])*sd
    np.testing.assert_allclose(draws[0], noise, atol=1e-8, rtol=0)
    return (full[:, :n], sd*raw[:, :n]), (grid, draws)


def evaluate(label, data, truth, words):
    x, noise = data
    rows = design(words)
    gram = (x.conj()@x.T).real
    distance = ((rows@gram)*rows).sum(1)
    gap = distance[:, None]-2*rows@(x.conj()@noise.T).real
    ref = words == truth
    np.testing.assert_allclose(gap[ref], 0, atol=1e-9)
    ranks = 1+(gap < -1e-8).sum(0)
    worst = words[gap.argmin(0)]
    print(label, 'fixed union ranks', ranks.tolist(), 'winner errors',
          [int(w^truth).bit_count() for w in worst], flush=True)
    # No reference-bearing zero alternative in the per-symbol scores.
    # Center every row relative to the symbol average for that interval.
    delta = x.reshape(40, 4, -1)
    mean = delta.mean(1, keepdims=True)
    residual = noise-mean.sum(0)
    centered = (delta-mean).reshape(160, -1)
    metric = 2*(centered.conj()@residual.T).real-(abs(centered)**2).sum(1)[:, None]
    for width in (2, 24):
        summaries = []
        for col in metric.T:
            bits, _, scores = paths(col.reshape(40, 4), width)
            pool = bits@(1 << np.arange(40))
            summaries.append((int(truth in pool), int(pool[scores.argmax()]^truth).bit_count()))
        print(label, width, 'listed and additive errors, original then fresh', summaries, flush=True)


def main():
    build()
    z, base, band, d, freq = receiver(S, I)
    models = [shifted(z, band, freq, d, j-1) for j in range(3)] + [z]*3
    pools = [project532.project(m, j%3)[0] for j, m in enumerate(models)]
    existing = np.unique(np.concatenate(pools+[np.array(base)]))
    truth = reference(S, I)
    assert len(existing) == 3822 and truth not in existing
    words = np.union1d(existing, [truth])
    whitened, locked = exact_bank(z, truth, base[2], freq)
    evaluate('pre-filter', whitened, truth, words)
    evaluate('locked', locked, truth, words)


if __name__ == '__main__':
    main()
