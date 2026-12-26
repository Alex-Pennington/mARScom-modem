# SPDX-License-Identifier: GPL-3.0-or-later
"""Reconstruct only the specified fixed grids and proposal sets.
Preserve 542 list definitions. Private cache, no reference in selection.
"""
from copy import copy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import os
from anchor542 import receiver, choose, shifted, times, np, grid, root
from challenge539 import project532, paths, losses
from noise537 import DEST, run
from channel542 import generate, recover, correlate, sample

OUT = Path('freeze543')
CASES = [(5420505, 1, [5420605, 5426002, 5425008]),
         (5411503, 5, [5426024, 5425041])]
EXPECTED = {5420605: [-3.2073, -4.0318], 5425008: [13.3202, 10.6932],
            5425041: [2.273, 3.3135]}


def lock(s, i, seeds):
    z, base, band, d, f = receiver(s, i)
    hz = choose(s, i, band, d, f)
    assert hz is not None
    rotation = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    models = [shifted(z, band, f, d, j-1) for j in range(3)]
    p = root/str(s)
    spec, order, old, sha, [stock] = json.loads((p/'receiver').read_text())
    assert sha == sha256((p/'audio').read_bytes()).hexdigest()
    with TemporaryDirectory(dir=DEST) as td:
        directory = Path(td)
        (directory/str(s)).mkdir()
        with patch.dict(os.environ, PAYLOAD524=str(s), NOISE526=str(old), SHIFT524='0',
                        TRACE529=str(directory/str(s)/'part'), PART537='0'):
            digest, (_, _, [out]), _ = run(spec, order, directory/'audio', False, DEST/'probe')
        assert digest == sha and out == stock
        clean = grid(s, i, directory, 'part').y
    noise = z.y-clean
    _, waves = generate([old, *seeds])
    comb = np.zeros(2*noise.shape[1]-1)
    comb[::2] = abs(noise[1])**2-np.mean(abs(noise[1])**2)
    start = correlate(abs(waves[0])**2, comb, mode='valid').argmax()
    pos, freq = recover(waves[0], noise[1], start)
    assert abs(freq-f) < 1e-7
    coords = pos+np.arange(-1,2)[:,None]+2*np.arange(noise.shape[1])
    samples = np.stack([sample(w, f, coords) for w in waves])
    scale = np.vdot(samples[0], noise).real/np.vdot(samples[0], samples[0]).real
    np.testing.assert_allclose(scale*samples[0], noise, rtol=0, atol=1e-8)
    for seed, w in zip(seeds, samples[1:]):
        y = z.y if seed == old else clean+scale*w
        yield seed, z, base, models, rotation, clean, y, sha, scale


def proposals(z, models, rotation, y, both):
    native = copy(z)
    native.y = y
    pools = []
    with patch.object(project532, 'paths', lambda q,n: paths(q,2)):
        for j, m in enumerate(models):
            m.y = y
            for bank in (native, m):
                pools.append(project532.project(bank, j)[0])
        for bank in ((native, models[1]) if both else (models[1],)):
            corrected = copy(bank)
            corrected.y = y*rotation
            pools.append(project532.project(corrected, 1)[0])
    return pools


def closest(v):
    leader = v.sum(1).argmin()
    gap = v-v[leader]
    stable = gap.sum(1)-np.maximum(0, gap.max(1))
    stable[leader] = np.inf
    rival = stable.argmin()
    k = gap[rival].argmax()
    assert gap[rival,k] > 0
    return leader, rival, k, stable[rival]


def freeze():
    OUT.mkdir(exist_ok=True, mode=0o700)
    for s, i, seeds in CASES:
        for seed, z, base, models, rot, clean, y, sha, scale in lock(s,i,seeds):
            pools = proposals(z, models, rot, y, seed not in EXPECTED)
            if seed == 5420605:
                pools.append(np.asarray(base))
            words = np.unique(np.concatenate(pools))
            m = copy(models[1])
            m.y = y*rot
            values = np.stack([losses(m, words, r) for r in (3,5)])
            checks = [closest(v) for v in values]
            if seed in EXPECTED:
                np.testing.assert_allclose([c[-1] for c in checks], EXPECTED[seed], atol=.000051, rtol=0)
            print(s, i, seed, len(words), [(int(k), round(float(a),5)) for _,_,k,a in checks], flush=True)
            np.savez(OUT/f'{seed}.npz', sha=sha, words=words, values=values, y=y, rot=rot,
                     clean=clean, scale=scale, s=s, i=i, bank=m.bank, start=m.start, guard=m.guard)


if __name__ == '__main__':
    freeze()
