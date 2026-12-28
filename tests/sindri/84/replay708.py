"""Compare D1/D2 probe references on retained first blocks only."""
from pathlib import Path
import hashlib
import subprocess
import sys
import numpy as np
from check703 import rotations


def audit(reader, roots):
    seen = set()
    for root, size in zip(roots, (14, 14, 12, 28, 36, 16), strict=True):
        rows = []
        for path in sorted(root.rglob('eq.stream')):
            d = path.parent
            digest = hashlib.sha256((d/'audio.wav').read_bytes()).digest()
            assert digest not in seen
            seen.add(digest)
            s = subprocess.check_output([reader.resolve(), d], text=True).split()
            x = np.fromfile(path, dtype='<c8', count=11520).reshape(288, 40)[:, 20:]
            ref = np.tile(rotations().conj().round(3), 72).reshape(288, 40)[:, 20:]
            for col in range(2):
                db = 10*np.log10(np.mean(abs(ref)**2)/(np.mean(abs(x-ref)**2)+1e-10))
                assert abs(db-float(s[col])) < .002
                if col == 0:
                    ref[-2, 1:16:2] *= -1
                    ref[-2:, 4:8] *= -1
                    ref[-2:, 12:16] *= -1
            data = (d/'plain.stream.bin').read_bytes()
            wrong = data != (d/'truth').read_bytes()
            rows.append([wrong, *map(int, s[2:])])
        a = np.asarray(rows)
        assert a.shape == (size, 4)
        print(root.name, size, 'affected', *np.count_nonzero(a, axis=0),
              'differences', *a[:, 1:].sum(axis=0), 'wrong with changed metric',
              np.count_nonzero(a[:, 0] & (a[:, 2] > 0)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]), map(Path, sys.argv[2:]))
