# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired admission check only. Add a carrier-corrected center to each
family. Retain the four original guards and both-family requirement.
Four new target innovations per fixed channel, one matched null each.
Require a new correct acceptance, zero wrong, lost correct or null picks.
No native proposal, payload edit or EOM inference on these locked grids.
"""
from copy import copy
from unittest.mock import patch
from anchor542 import choose, receiver, shifted, draws, np, times, reference
from challenge539 import project532, paths, losses


def decision(z, aligned, pools):
    words = np.unique(np.concatenate(pools))
    winner = None
    for m in (z, aligned):
        for radius in (3, 5):
            v = losses(m, words, radius)
            j = v.sum(1).argmin()
            if winner is not None and winner != words[j]:
                return None
            winner = int(words[j])
            delta = np.delete(v, j, axis=0)-v[j]
            if np.min(delta.sum(1)-np.maximum(0,delta.max(1))) <= 1e-7:
                return None
    if all(any(winner in p for p in pools[k::2]) for k in (0, 1)):
        return winner
    return None


def pair(z, models, y, rotation):
    native = copy(z)
    native.y = y
    for m in models:
        m.y = y
    pools = []
    with patch.object(project532, 'paths', lambda q,n: paths(q,2)):
        for j, m in enumerate(models):
            for bank in (native, m):
                pools.append(project532.project(bank, j)[0])
        old = decision(native, models[1], pools)
        for bank in (native, models[1]):
            corrected = copy(bank)
            corrected.y = y*rotation
            pools.append(project532.project(corrected, 1)[0])
        new = decision(native, models[1], pools)
    return old, new


def test(s, i, first):
    z, base, band, d, f = receiver(s, i)
    hz = choose(s, i, band, d, f)
    assert hz is not None
    models = [shifted(z, band, f, d, j-1) for j in range(3)]
    rotation = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    # Use only the first four draws. Reconstruct the paired noise-only
    # observation by subtracting the locked clean waveform at all timings.
    targets = draws(s, i, z, first, f)[1:5]
    from noise537 import DEST, Path, os, run, json
    from tempfile import TemporaryDirectory
    from consensus540 import root, grid
    spec, order, seed, sha, [expected] = json.loads((root/str(s)/'receiver').read_text())
    with TemporaryDirectory(dir=DEST) as tmp:
        directory = Path(tmp)
        p = directory/str(s)
        p.mkdir()
        with patch.dict(os.environ, PAYLOAD524=str(s), NOISE526=str(seed), SHIFT524='0',
                        TRACE529=str(p/'part'), PART537='0'):
            digest, (_, _, [result]), _ = run(spec, order, p/'audio', False, DEST/'probe')
        assert digest == sha and result == expected
        clean = grid(s, i, directory, 'part').y
    trials = []
    for k, y in enumerate(targets):
        signal = pair(z, models, y, rotation)
        null = pair(z, models, y-clean, rotation)
        trials.append((signal, null))
    truth = reference(s, i)
    total = np.zeros(4, int)
    for k, ((a, b), null) in enumerate(trials):
        counts = [(a != truth and b == truth), (a == truth and b != truth),
                  (b is not None and b != truth), (null[1] is not None)]
        total += np.array(counts, int)
        print(s, first+k, 'signal errors', [None if w is None else int(w^truth).bit_count()
                                           for w in (a,b)], 'null picks',
              [int(w is not None) for w in null], flush=True)
    return total


if __name__ == '__main__':
    total = test(5420505, 1, 5426001) + test(5411503, 5, 5426021)
    print('gains/losses/wrong/null', total, 'pass', total[0] > 0 and not total[1:].any())
