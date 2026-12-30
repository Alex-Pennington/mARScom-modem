# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare phase evidence before refinement against paired observed words."""
import json
from separate604es import select, SELECTED
from partition604er import run, Path, sys, TemporaryDirectory
from screen604ab import cases
from archive604de import parse
from shared604ad import word
from trace604et import MARKER
from digit604bv import np, coherent, project


def signals(root):
    for order, _, (t, _, _) in select(root):
        if t[0] in (SELECTED[0], SELECTED[2]):
            yield t, order
            if order == 1:
                yield [t[0], 8, *t[2:]], order
    for label in ('low-29126423', 'high-29126423'):
        seed, snr, fo, ppm, lag, db, hi, mode, order = dict(cases())[label]
        yield [seed, snr, fo, ppm, lag, db, 300, hi, mode], order


def collect(root, d):
    with TemporaryDirectory() as tmp:
        for t, order in signals(root):
            a, _ = run(Path(tmp), d/'baseline', t, order)
            b, raw = run(Path(tmp), d/'archive604de', t, order)
            assert a == b
            lines = [s for s in raw.decode().splitlines()
                     if s.startswith(('Training ', 'Soft ', 'Trace ', 'Quality '))]
            print(t[0], t[1], 'matched', len(lines), flush=True)
            (d/f'eu-{t[0]}-{t[1]}.json').write_text(json.dumps([a[0], a[1], lines]))



def choose(pair):
    a, b = pair
    np.testing.assert_array_equal(a[1], b[1])
    np.testing.assert_array_equal(a[2], b[2])
    np.testing.assert_allclose(abs(a[0]), abs(b[0]), atol=1e-10, rtol=1e-12)
    values = []
    for c, u, labels, soft in pair:
        q = coherent(c, u, labels)
        np.testing.assert_allclose(project(q), soft, atol=1e-9, rtol=1e-12)
        values.append(q[np.arange(40), labels].sum())
    delta = float(values[1]-values[0])
    assert np.isfinite(delta)
    return int(delta > 1e-9), delta


def read(d, seed, level):
    ref, arms, log = json.loads((d/f'eu-{seed}-{level}.json').read_text())
    traces = [[s.split() for s in log if s.startswith(f'Trace {i} ')] for i in (0, 1)]
    assert all(a[:2] == [1, 1] for a in arms)
    assert arms[0][4] == arms[1][4]
    for j in range(arms[0][4]):
        pair = [parse(log, i, j) for i in (0, 1)]
        assert traces[0][j][2:5] == traces[1][j][2:5] and traces[0][j][3] == '0'
        final = [int(x[j][-1]) for x in traces]
        for i, arm in enumerate(arms):
            v, m = word(arm[-1] + (MARKER if arm[2] else ''), j)
            assert (final[i] & m) == v
        t, mask = word(ref+MARKER, j)
        yield j, pair, final, t, mask


def report(d):
    for seed, level in [(4802604, -5), (4802604, 8), (4908437, -5),
                        (29126423, -3), (29126423, 8)]:
        n = switches = changed = 0
        totals = np.zeros(3, int)
        for j, pair, final, t, mask in read(d, seed, level):
            idx, delta = choose(pair)
            a, b = [x & mask for x in final]
            out = (a, b)[idx]
            errors = [(w^t).bit_count() for w in (a, b, out)]
            totals += errors
            n += 1
            switches += idx
            changed += a != out
            if a != b or errors[0]:
                print(seed, level, j, 'errors', errors, 'delta', delta,
                      'new bits', ((out^t) & ~(a^t)).bit_count())
        print(seed, level, 'n/flat/changed', n, switches, changed, 'errors', totals)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, folder = (Path(x).resolve() for x in sys.argv[1:])
    collect(root, folder)
    report(folder)
