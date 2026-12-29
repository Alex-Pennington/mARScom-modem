"""Validate paired captures and compare the four equalizer streams offline."""
from pathlib import Path
import sys
import numpy as np
import json
from shadow719 import CASES, LABELS
from path715 import nearest, points, tally, trace


def checked(q, path, *, nonclean=()):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    assert len(rows) == len({r['pcm'] for r in rows})
    keys = ((seed, label) for _, seed in CASES for label in LABELS)
    for r, key in zip(rows, keys, strict=True):
        assert (r['seed'], r['label']) == key
        e = r['whole']
        assert e == r['stream'] and e['ok'] and e['eom']
        assert e['clean'] == (key not in nonclean)
        assert e['detected'] == '12800US' and not e['compared'] and not e['sign_errors']
        assert not any(e['erased']) and e['bits'] == (960 if key[1]=='short' else 1920)
        assert e['errors'] == e['first'] and e['exact'] == (e['errors'] == 0)
        n = min(e['bits']//6, 256)
        u, v, a, b, sep = np.asarray(e['samples']).T
        y = a+u+1j*(b+v)
        native = nearest(q, y)
        assert abs(q[native]-(a+1j*b)).max() < 1e-9
        assert np.allclose(np.partition(abs(q[native, None]-q)**2, 1)[:, 1], sep)
        # Exact intact decision or direct transmitter XOR mask for a damaged control.
        if key[1] == 'full':
            ref = native.copy()
            if not e['exact']:
                for bit in e['bad_bits']:
                    ref[bit//6] ^= 1 << (5-bit%6)
        bad = [6*j+k for j, word in enumerate(ref[:n]^native[:n])
               for k in range(6) if word & (1 << (5-k))]
        assert len(bad) == e['errors'] and sorted({b//6 for b in bad}) == e['bad_symbols']
        if 'bad_bits' in e:
            assert bad == e['bad_bits']
        yield e, key, y, native, ref, n


def audit(q, path):
    totals = np.zeros((4, 2, 5), dtype=int)
    used = []
    wrong = 0
    for e, key, y, native, ref, n in checked(q, path):
        wrong += not e['exact']
        z = np.asarray(e['shadow']).reshape(3, 256, 2)
        values = np.vstack((y, z[:, :, 0]+1j*z[:, :, 1]))
        assert abs(values[:, 0]-y[0]).max() < 1e-10
        used.append(e['used'])
        bits = []
        for rows, v in zip(totals, values, strict=True):
            x, _ = trace(q, v)
            for row, out in zip(rows, [nearest(q, v), nearest(q, x)], strict=True):
                scores = tally(out, native, ref, n)
                row += scores
                bits.append(scores[0])
        print('bits', key, bits, e['used'])
    print('wrongs', wrong)
    print('eligible', np.min(used, axis=0), np.max(used, axis=0))
    for name, rows in zip(('stock', 'fixed taps', 'fixed phase', 'both'), totals, strict=True):
        print(name, rows.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), Path(sys.argv[2]))
