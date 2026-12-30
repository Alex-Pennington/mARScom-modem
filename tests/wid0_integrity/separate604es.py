# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired block-6 noise intervention on four disjoint signals."""
from partition604er import Path, sys, np, run, regions, errors, TemporaryDirectory
from silent604dy import image, MANIFEST, json, score, sha256
from lagtransfer604ek import FRESH, SEEDS, DW


def select(root):
    files = image(root, MANIFEST)
    exclude = set(FRESH + SEEDS + DW)
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order == 1 or r[0][0] >= 4900016) and r[0][0] not in exclude
                and r[0][1] == -5 and r[0][4] == .5 and len(r[1]) >= 70
                and r[2][0][:4] == [1, 1, 1, 4*len(r[1])] and r[2][0][5] == 0]
        for label in ('WWW', 'EEE'):
            choices = [r for r in rows if score(r) == label and
                       (label == 'EEE' or r[1][60:70] != r[2][0][-1][60:70])]
            def key(r):
                seed = r[0][0]
                return r[0][5] != 6, sha256(f'604es-{seed}'.encode()).digest()
            yield order, label, min(choices, key=key)


SELECTED = (4802604, 4803252, 4908437, 4908279)


def changes(ref, original, arm):
    counts = errors(ref, arm)
    if counts is None:
        return None
    old = int(ref, 16) ^ int(original, 16)
    new = int(ref, 16) ^ int(arm[-1], 16)
    return counts[6], sum(counts) - counts[6], (new & ~old).bit_count()


def check(scratch, exe, order, record):
    t, ref, arms = record
    for mask in (0, 7, 2, 5):
        (truth, result, _), trace = run(scratch, exe, t, order + 10*mask)
        header, raw = trace.split(b'\n', 1)
        payload, n = map(int, header.split())
        y = np.frombuffer(raw, dtype=np.float64)
        assert truth == ref and len(y) == n
        if mask == 0:
            assert result[0] == arms[0][:5]+arms[0][-1:]
            a = y
            partition = regions(payload, n, t[3])
        elif mask == 7:
            b = y
            assert (a != b).all()
        else:
            np.testing.assert_array_equal(y, np.where(partition & mask, b, a))
        print(t[0], mask, result[0][:5], changes(ref, arms[0][-1], result[0]),
              'flat errors', errors(ref, result[1]), flush=True)


def report(root, d):
    cases = list(select(root))
    assert tuple(r[0][0] for _, _, r in cases) == SELECTED
    with TemporaryDirectory() as tmp:
        for order, _, record in cases:
            check(Path(tmp), d/'partition604er', order, record)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
