"""Truth-only bounds on combinations of four recorded equalizer outputs."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np

from common728 import captures
from geometry727 import check, feasible
from hold732 import CASES, LABELS
from lower725 import records
from switch731 import nearest, points, select


def support(q, label, x):
    # For nonnegative weights w, target r beats rival p only if
    # 2 Re(sum(w*x) conj(p-r)) <= |p|^2 - |r|^2.
    r = q[label]
    p = np.delete(q, label)
    projection = 2*((p-r).conj()[:, None]*x).real
    gaps = abs(p)**2-abs(r)**2
    # A strictly smaller radius and positive projection for every branch
    # prove that this rival beats the target for every nonnegative mixture.
    rival = np.any((gaps < -1e-8) & (projection.min(axis=1) > 1e-8))
    # A coordinate reflection or permutation has exactly equal radius.
    # A positive projection still excludes the target unless every weight
    # vanishes. The all-zero output is an origin tie, never a strict win.
    equal = np.array([sorted((abs(t.real), abs(t.imag))) ==
                      sorted((abs(r.real), abs(r.imag))) for t in p])
    if (equal & (projection.min(axis=1) > 1e-8)).any():
        return False, True
    ok = feasible(q, label, 0j, x, [(0, None)]*len(x))
    assert not (ok and rival)
    return bool(ok), bool(rival)


def inputs(q, files):
    yield from captures(q, files[:-1])
    yield from records(q, files[-1], CASES, LABELS)


def audit(q, files):
    stress, controls = Counter(), Counter()
    raw = {}
    for path in files:
        for line in path.read_text().splitlines():
            row = json.loads(line)
            key = row['seed'], row['label']
            assert key not in raw
            raw[key] = row
    seen = set()
    for key, y, z, native, ref, n in inputs(q, files):
        seed, label = key
        assert key not in seen
        seen.add(key)
        if label != '00' and not (seed in range(7320101, 7320105) and label == '30'):
            continue
        copy = np.asarray(raw[key]['whole']['shadow']).reshape(3, 256, 2)
        v = np.vstack([y, copy[:, :, 0]+1j*copy[:, :, 1]])
        assert n == 256 and np.array_equal(z, v[1])
        _, pred = select(q, y, z)
        out = pred['fixed']
        pos = np.flatnonzero((out if label == '00' else native) != ref)
        if label != '00':
            assert np.array_equal(out, ref)
        counts = Counter(blocks=1, tested=len(pos))
        blocked = []
        for j in pos:
            two, pair_rival = support(q, ref[j], v[:2, j])
            four, all_rival = support(q, ref[j], v[:, j])
            assert four or not two
            if not four:
                blocked.append(int(j))
            counts.update(two_fail=int(not two), four_fail=int(not four),
                          two_rival=int(pair_rival), four_rival=int(all_rival))
        counts.update(pair_blocked=int(counts['two_fail'] > 0), blocked=int(bool(blocked)),
                      explicit=int(counts['four_rival'] > 0))
        print(*key, dict(counts), blocked)
        (stress if label == '00' else controls).update(counts)
    assert seen == set(raw) and len(seen) == 220
    assert stress['blocks'] == 13 and controls['blocks'] == 4
    assert controls['two_fail'] == 0
    print('stress', dict(stress))
    print('controls', dict(controls))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
    audit(points(Path(sys.argv[1])), list(map(Path, sys.argv[2:])))
