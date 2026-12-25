# SPDX-License-Identifier: GPL-3.0-or-later
"""One conditional paired check, eight new noise draws per saved lock.
Test fourth-degree common-component training as a candidate source.
Require an extra correct winner on B1 and zero lost correct winners or
increased word errors across all four cases. No decoder or EOM decisions.
Check the guarded union separately at original B1 and on a locked null.
"""
from copy import copy
from unittest.mock import patch
from bracket542 import receiver, reference, shifted, np, draws, times, estimate_gains, score
from challenge539 import decision, project532
from evidence539 import observations

CASES = [(5420505, 1, 5424001), (5420502, 5, 5424021),
         (4806902, 2, 5424041), (5411503, 5, 5424061)]


def compare(s, i, first):
    z, base, band, d, f = receiver(s, i)
    model = shifted(z, band, f, d, 0)
    common = model.bank.mean(1).sum(0).T
    t = times(model)
    y = draws(s, i, z, first, f)[1:]
    predictions = []
    for observed in y:
        choices = []
        for degree in (2, 4):
            g = estimate_gains(common, observed, t, t, degree)[:, 1]
            choices.append(score(model, g, observed[1]))
        predictions.append(choices)
    truth = reference(s, i)
    errors = np.array([[int(w^truth).bit_count() for pool, w in row] for row in predictions])
    listed = np.array([[truth in pool for pool, w in row] for row in predictions])
    assert np.all(listed[errors == 0])
    a, b = errors.T
    print(s, 'listed', listed.sum(0).tolist(), 'wins', (errors == 0).sum(0).tolist(),
          'gains/losses/worse', int(sum((a>0)&(b==0))), int(sum((a==0)&(b>0))), int(sum(b>a)),
          'paired errors', errors.tolist(), flush=True)
    if s == 5420505:
        # A pure-noise block at the frozen receiver coordinates. Keep the
        # original pass candidates as competitors. This is a stress test.
        _, _, clean = observations(s, i, z, (truth, base[-1]))
        noise = copy(z)
        # Only center is known from observations. Reconstruct adjacent
        # clean timings from the source trace before testing all six lists.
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
            grids = grid(s, i, directory, 'part').y
        np.testing.assert_allclose(clean, grids[1], atol=1e-9, rtol=0)
        noise.y = y[0]-grids
        original = project532.project
        def both(m, j):
            low, high = [original(m, j, degree) for degree in (2, 4)]
            return np.union1d(low[0], high[0]), low[1], low[2]
        with patch.object(project532, 'project', both):
            for label, current in [('original', z), ('null', noise)]:
                words, pick, reason = decision(current, base, band, d, f)
                print(label, 'union size', len(words), 'listed', truth in words, reason,
                      'chosen errors', None if pick is None else int(pick^truth).bit_count(), flush=True)
    return int(sum((a>0)&(b==0))), bool(np.any(b>a))


if __name__ == '__main__':
    results = [compare(*case) for case in CASES]
    print('source screen', results[0][0] > 0 and not any(worse for _, worse in results))
