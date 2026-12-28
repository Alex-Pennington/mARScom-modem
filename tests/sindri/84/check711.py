"""Validate held-out first-block direction scores and release outcomes."""
from pathlib import Path
import sys
import numpy as np
from direction711 import supports, indices, rotations, predict


def audit(root):
    paths = sorted(root.rglob('eq.stream'))
    assert len(paths) == 20
    table = np.zeros((2, 5), dtype=int)
    for path in paths:
        d = path.parent
        seed, twin, arm = d.relative_to(root).parts
        bit = {7110101: 251, 7110102: 411}[int(seed)]
        shift, gain = map(float, arm.split('_'))
        data = (d/'plain.stream.bin').read_bytes()
        truth = (d/'truth').read_bytes()
        assert len(data) == len(truth) == 300
        assert data == (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes()
        lines = (d/'observe.log').read_text().splitlines()
        assert any(' stream_ok=1 ' in l and ' stream_eom=1 ' in l for l in lines)
        assert not any(l.startswith('FALLBACK646') for l in lines)
        assert [l.split()[1] for l in lines if l.startswith('SEQ645 ')][-1] == '1'
        blocks = [l for l in lines if l.startswith('  block ')]
        assert len(blocks) == 4 and all(' pass=1 ' in l for l in blocks)
        assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
        assert int(next(l.split()[1] for l in lines if l.startswith('FINISH646 '))) > 0
        scores, tilt = predict(path, data)
        errors = [i for i in range(2400) if (truth[i//8]^data[i//8]) >> (i%8) & 1]
        assert errors == ([bit] if twin == '0' and gain < 0 else [])
        z = np.fromfile(path, dtype='<c8', count=11520)*np.tile(rotations(), 72)
        e = (abs(z.real)-1)**2+z.imag**2
        positions = indices()[supports()].reshape(680, 40)
        assert positions.min() >= 0 and positions.max() < len(z)-1
        left = np.array([e[v[v > 0]-1].mean() for v in positions])
        right = e[positions+1].mean(axis=1)
        peak = np.maximum(e[positions+1], e[np.maximum(positions-1, 0)])
        peak[positions == 0] = e[1]
        joint = np.minimum(peak, e[positions]).mean(axis=1)
        assert np.allclose(right-left, tilt, atol=1e-12, rtol=0)
        assert [s[0] for s in scores] == [abs(right-left).argmax(), joint.argmax()]
        for row, (winner, delta, direction) in zip(table, scores):
            row += [bool(shift) and winner == bit, bool(shift) and direction == np.sign(shift),
                    bool(errors) and winner == bit, bool(errors) and delta < 0, not errors and delta < 0]
    print(table.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]))
