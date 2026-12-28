"""Score all complete single-bit rivals using only first-block receiver evidence."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
from check703 import code, indices, rotations


def supports():
    impulse = np.flatnonzero(list(code([1]+[0]*6)))
    assert len(impulse) == 10
    result = impulse + np.arange(680)[:, None]*2
    assert result.max() == 1371
    return result


def costs(path, data, support):
    # 686 unflushed decisions. A complete error event needs six following bits.
    eq = np.fromfile(path, dtype='<c8', count=11520)
    x = (eq*np.tile(rotations(), 72))[indices()[:1372]]
    b = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')[:686]
    u = x*(1-2*np.fromiter(code(b), dtype=int))[:, None]
    scores = []
    for centers in ((1.,), (1., -.68), (1., -.68, .16)):
        # Each position shares one treatment across its four copies.
        def cost(z):
            return np.min([np.mean(abs(z-c)**2, axis=1) for c in centers], axis=0)
        delta = (cost(-u)-cost(u))[support].sum(axis=1)
        # Cross-check by removing the common within-position scatter.
        m = u.real.mean(axis=1)
        def reduced(v):
            return np.min([(v-c)**2 for c in centers], axis=0)
        assert np.allclose(delta, (reduced(-m)-reduced(m))[support].sum(axis=1),
                           rtol=0, atol=1e-10)
        winner = int(delta.argmin())
        scores.append((winner, delta[winner]))
    return scores


def audit(roots):
    support = supports()
    for bit, row in enumerate(support):
        assert np.array_equal(row, np.flatnonzero(list(code(i == bit for i in range(686)))))
    totals = Counter()
    for root, size in zip(roots, (14, 14, 12, 28, 36, 16), strict=True):
        counts = Counter()
        paths = sorted(root.rglob('eq.stream'))
        assert len(paths) == size
        for path in paths:
            d = path.parent
            data = (d/'plain.stream.bin').read_bytes()
            assert data == (d/'observe.cat').read_bytes() and len(data) == 300
            scores = costs(path, data, support)
            truth = (d/'truth').read_bytes()
            assert len(truth) == len(data)
            errors = [j for j in range(2400) if (data[j//8]^truth[j//8]) >> (j % 8) & 1]
            assert all(j < 680 for j in errors)
            counts['wrong' if errors else 'exact'] += 1
            for i, (bit, delta) in enumerate(scores):
                if delta < 0:
                    counts[i, 'flag' if errors else 'loss'] += 1
                    counts[i, 'recover'] += int(errors == [bit])
            print(root.name, d.relative_to(root), errors,
                  *[f'{bit}@{v:.6f}' for bit, v in scores])
        totals.update(counts)
        summary(root.name, counts)
    summary('all', totals)


def summary(label, counts):
    print('summary', label, counts['exact'], counts['wrong'],
          *[tuple(counts[i, k] for k in ('flag', 'loss', 'recover')) for i in range(3)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(map(Path, sys.argv[1:]))
