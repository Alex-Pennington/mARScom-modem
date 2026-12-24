# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the two fresh wrong deliveries using the paired receiver logger."""
from rivals527 import dest, os, run, setup
from audit525 import root, audit, read
from rotate527 import inspect
from fold527 import candidates, residuals
import numpy as np


def capture(seed, noise, expected):
    t, order = setup(4701030)
    path = root / str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise),
                      OUT525=str(path), SHIFT524='0')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=dest/'probe')
    other, (_, ref, arms), _ = run([*t[:-1], '023'], order, path, True, root/'probe')
    assert digest.startswith(expected) and other == digest and truth == ref and arms[0] == stock
    assert stock[1] and stock[2] and stock[3] == 4 * len(truth)
    path.unlink()
    files = list(root.glob(f'{seed}.*.3'))
    assert len(files) == 1
    index = int(files[0].name.split('.')[1])
    z = read(seed, index)
    assert (z.stock ^ z.truth).bit_count() == (int(truth, 16) ^ int(stock[-1], 16)).bit_count()
    audit(z)
    _, w, _, pos = candidates(z)
    true = np.flatnonzero(w == z.truth)
    top = list(dict.fromkeys([*w[:8], z.truth, z.initial, z.stock]))
    loss, _ = residuals(z, top)
    print(seed, 'truth rank', int(true[0])+1 if len(true) else None,
          'state leader rank', pos+1, 'top8/initial/stock errors',
          [(int(v) ^ z.truth).bit_count() for v in [*w[:8], z.initial, z.stock]],
          'held advantage truth over top8', np.round(1000*(loss[:8]-loss[top.index(z.truth)]).sum(1), 4),
          flush=True)
    inspect(seed, index)


if __name__ == '__main__':
    capture(5270201, 5270301, '275a9ec8190b3383')
    capture(5270203, 5270303, '300becfe6eb2d0cf')
