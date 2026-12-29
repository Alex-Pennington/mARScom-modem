"""Compare a fixed known-join crop to the original buffered decode."""
import json
import os
from pathlib import Path
import tempfile

from busy959 import build, edit, replay
from gate960 import gate


def crop(driver):
    anchor = 'score(fixture.c_str(),'
    return '#include <cstdlib>\n' + edit(driver, anchor, '''
        if (std::getenv("CROP961")) {
          if (join < 960) std::abort();
          audio.erase(audio.begin(), audio.begin() + (join - 960));
          join = 960;
        }
        ''' + anchor)


def peaks(row):
    return [(int(d[1]) - row['join'], float(d[2])) for d in map(str.split, row['events'])
            if d[0] == 'DET' and abs(int(d[1]) - row['join']) <= 96]


def study(root, seed):
    os.environ.pop('CROP961', None)
    full = list(replay(root, seed, 27))
    os.environ['CROP961'] = '1'
    for x, y in zip(full, replay(root, seed, 27), strict=True):
        assert x['seed'] == y['seed'] and x['arm'] == y['arm']
        assert x['join'] == 24277 and y['join'] == 960
        a, b = peaks(x), peaks(y)
        same = len(a) == len(b) == 1 and a[0][0] == b[0][0]
        print(json.dumps(dict(full=x, crop=y, same_peak=same)), flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), crop, gate)
        for base in (9600101, 9610101):
            study(Path(tmp), base)


def check(rows):
    """Verify exposure, peak identity and delivery without counting arms as inputs."""
    offsets = [5, 24, 5, 5, 5, 25, 5, 5]
    starts = [11, 25, 10, 14, 8, 25, 7, 11]
    for i, row in zip(range(24), rows, strict=True):
        x, y = row['full'], row['crop']
        k = i // 3
        seed, arm = 9600101 + k % 4 + 10000 * (k // 4), i % 3 - 1
        for z in (x, y):
            assert (z['seed'], z['arm']) == (seed, arm)
            assert not z['wrong'] and not z['extra_clean']
        (a, m), = peaks(x)
        (b, n), = peaks(y)
        assert row['same_peak'] and a == b == offsets[k] and abs(m-n) < 1e-6
        assert x['first_exact'] and x['first_clean'] == (k == 3)
        assert y['second_exact'] and y['second_clean'] == (k != 5)
        assert y['second_join_error'] == starts[k]
        hit = k in (0, 7) or (arm == 1 and k in (1, 2, 4, 6))
        assert x['second_exact'] == x['second_clean'] == hit
        assert x['second_join_error'] == (starts[k] if hit else -1)
