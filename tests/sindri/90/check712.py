"""Use clean/noise seeds one and two for calibration, then three and four for testing."""
from pathlib import Path
import sys
import numpy as np
from residual712 import CASES, LABELS
from check671 import collect


def scores(samples):
    u, v, p, q, sep = np.array(samples).T
    assert len(u) == 256 and (sep > 0).all()
    e = 4*(u*u+v*v)/sep
    # Positive when points are radially compressed.
    inward = -(p*u+q*v)/(p*p+q*q)
    columns = []
    for y, width in [(e, 2), (e, 16), (inward, 16)]:
        w = np.convolve(y, np.ones(width)/width, mode='valid')
        assert np.allclose(w, np.lib.stride_tricks.sliding_window_view(y, width).mean(axis=1))
        columns.append(w.max())
    return columns, int(np.argmax(e[1:]+e[:-1]))


def audit(path):
    events = collect(path.read_text().splitlines(), CASES, LABELS)
    assert all(e['clean'] and e['ok'] and not any(e['erased']) and not e['sign_errors']
               for e in events)
    data = []
    for j, e in enumerate(events):
        s, index = scores(e['samples'])
        bad = e['bad_symbols']
        assert all(0 <= k < 256 for k in bad) and bool(bad) == bool(e['errors'])
        hit = index in bad or index+1 in bad
        print('score', CASES[j//len(LABELS)][1], LABELS[j%len(LABELS)], e['errors'],
              e['snr'][0], *[round(x, 6) for x in s], index, int(hit))
        data.append(s)
    x = np.array(data)
    exact = np.array([e['exact'] for e in events])
    train = np.arange(len(events)) < 2*len(LABELS)
    # Smallest observed wrong score catches all calibration errors including ties.
    threshold = x[train & ~exact].min(axis=0)
    print('threshold', threshold)
    for name, mask in [('cal', train), ('test', ~train)]:
        valid = x[mask & exact]
        wrong = x[mask & ~exact]
        print(name, len(valid), len(wrong), 'loss', (valid >= threshold).sum(axis=0),
              'miss', (wrong < threshold).sum(axis=0))
        print('exact maxima', valid.max(axis=0), 'wrong minima', wrong.min(axis=0))
    for i, j in enumerate(range(0, len(events), len(LABELS))):
        f = events[j]
        for k in range(j+3, j+len(LABELS)):
            if not events[k]['exact']:
                print('paired', CASES[i][1], LABELS[k-j],
                      round(events[k]['snr'][0]-f['snr'][0], 3), x[k]-x[j])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]))
