"""Select a one-bit event by its neighbors. No reference samples in scoring."""
from pathlib import Path
import sys
import numpy as np
from fit709 import supports, code, indices, rotations
from trim710 import fit


def predict(path, data):
    ix = indices()[:1372]
    events = supports()
    z = np.fromfile(path, dtype='<c8', count=11520)*np.tile(rotations(), 72)
    residual = np.minimum(abs(z-1)**2, abs(z+1)**2)
    # At index zero the previous sample is unavailable. Normalize by actual count.
    left = np.r_[np.nan, residual[:-1]][ix]
    right = np.r_[residual[1:], np.nan][ix]
    sides = np.stack([np.nanmean(x[events], axis=(1, 2)) for x in (left, right)])
    tilt = sides[1]-sides[0]
    # Alternative: a real center and its most disturbed neighbor must both deviate.
    joint = np.nanmean(np.minimum(residual[ix], np.fmax(left, right))[events], axis=(1, 2))
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')
    sign = 1-2*np.fromiter(code(bits[:686]), dtype=int)
    m = z[ix].real.mean(axis=1)*sign
    out = []
    for score in (abs(tilt), joint):
        bit = int(score.argmax())
        _, delta = fit(m, events[bit:bit+1])
        out.append((bit, delta, np.sign(tilt[bit])))
    return out, tilt


def audit(roots):
    totals = np.zeros((2, 3), dtype=int)
    for study, root, size in zip((706, 707, 708), roots, (28, 36, 16), strict=True):
        paths = sorted(root.rglob('eq.stream'))
        assert len(paths) == size
        result = np.zeros_like(totals)
        location = np.zeros((2, 3), dtype=int)
        direction = np.zeros(4, dtype=int)
        pairs = {}
        for path in paths:
            d = path.parent
            data = (d/'plain.stream.bin').read_bytes()
            scores, tilt = predict(path, data)
            truth = (d/'truth').read_bytes()
            assert len(data) == len(truth) == 300 and data == (d/'observe.cat').read_bytes()
            seed, twin, arm = d.relative_to(root).parts
            bit = {1: 2, 2: 102}[int(seed[-1])]
            a, b = arm.split('_')
            shift, g = {706: (int(float(a)), float(b)/100),
                        707: (-3 if bit == 2 else 3, float(a)), 708: (0, float(b))}[study]
            errors = [i for i in range(2400) if (data[i//8]^truth[i//8]) >> (i%8) & 1]
            assert errors == ([bit] if twin == '0' and g < 0 else [])
            if g != 1 and shift:
                direction += [1, np.sign(tilt[bit]) == np.sign(shift),
                              *[s[2] == np.sign(shift) for s in scores]]
                if study == 706:
                    pairs.setdefault((seed, twin, g), []).append(np.sign(shift)*tilt[bit])
            for j, (pred, delta, _) in enumerate(scores):
                if g != 1:
                    location[j] += [1, pred == bit, bool(errors) and pred == bit]
                if delta < 0:
                    result[j] += [bool(errors), not errors, errors == [pred]]
            print(seed, twin, arm, errors, round(float(tilt[bit]), 6),
                  *[f'{i}@{v:.6f}' for i, v, _ in scores])
        if pairs:
            assert len(pairs) == 12 and all(len(x) == 2 for x in pairs.values())
            print('shift pairs', sum(min(x) > 0 for x in pairs.values()))
        print(study, direction.tolist(), location.tolist(), result.tolist())
        totals += result
    print('totals', totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(map(Path, sys.argv[1:]))
