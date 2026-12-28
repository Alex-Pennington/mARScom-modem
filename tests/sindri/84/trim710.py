"""Test two location-blind ways of reducing sensitivity to neighboring symbols."""
from pathlib import Path
import sys
import numpy as np
from fit709 import code, indices, rotations, supports, costs


def fit(u, support):
    def distance(v):
        return np.minimum.reduce([(v-c)**2 for c in (1., -.68, .16)])
    delta = (distance(-u)-distance(u))[support].sum(axis=1)
    bit = int(delta.argmin())
    return bit, delta[bit]


def audit(roots):
    support = supports()
    total = np.zeros((3, 3), dtype=int)
    for root, size in zip(roots, (14, 14, 12, 28, 36, 16), strict=True):
        rows = sorted(root.rglob('eq.stream'))
        assert len(rows) == size
        result = np.zeros_like(total)
        for path in rows:
            d = path.parent
            data = (d/'plain.stream.bin').read_bytes()
            bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')
            sign = 1-2*np.fromiter(code(bits[:686]), dtype=int)
            z = np.fromfile(path, dtype='<c8', count=11520)*np.tile(rotations(), 72)
            u = z[indices()[:1372]]*sign[:, None]
            scatter = (abs(u.real)-1)**2+u.imag**2
            keep = np.argsort(scatter, axis=1, kind='stable')[:, :3]
            centers = [u.real.mean(axis=1), np.median(u.real, axis=1),
                       np.take_along_axis(u.real, keep, axis=1).mean(axis=1)]
            scores = [fit(m, support) for m in centers]
            baseline = costs(path, data, support)[-1]
            assert scores[0][0] == baseline[0] and abs(scores[0][1]-baseline[1]) < 1e-10
            truth = (d/'truth').read_bytes()
            errors = [j for j in range(2400) if (data[j//8]^truth[j//8]) >> (j % 8) & 1]
            for row, (bit, delta) in zip(result, scores):
                if delta < 0:
                    row += [bool(errors), not errors, errors == [bit]]
        print(root.name, result.tolist())
        total += result
    print('total', total.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(map(Path, sys.argv[1:]))
