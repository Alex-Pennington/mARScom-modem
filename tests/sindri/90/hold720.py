"""Independent fixed-tap screening using the 719 scratch observer."""
from pathlib import Path
import sys
import numpy as np
import check719
import shadow719


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check719.CASES = shadow719.CASES = [
        ('clean' if i % 2 else 'noise', 7200100+i) for i in range(1, 5)]
    check719.LABELS = shadow719.LABELS = ('full', 'low', 'short', '90', '80', '70', '60')
    if sys.argv[1] == '--check':
        q, path = check719.points(Path(sys.argv[2])), Path(sys.argv[3])
        check719.audit(q, path)
        for e, key, _, native, _, n in check719.checked(q, path):
            assert "bad_bits" in e
            if n < 256:
                z = np.array(e["shadow"]).reshape(3, 256, 2)[2]
                x, _ = check719.trace(q, z[:, 0]+1j*z[:, 1])
                print(key, "both tail", np.flatnonzero(check719.nearest(q, x)[n:] != native[n:])+n)
    else:
        shadow719.observe(*(Path(s).resolve() for s in sys.argv[1:]))
