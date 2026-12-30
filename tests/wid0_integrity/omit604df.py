# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the incoming refined word with the final winner under interval omissions."""
from archive604de import (np, Path, sys, arguments, CALLS, replay, roster, pack,
                          patch, fragment604ac)
from interval604ce import chdir, TemporaryDirectory, observer, build


def gaps(mat, energy):
    assert mat.shape == (2, *energy.shape) and np.all(energy > 0)
    full = mat.sum(1)/energy.sum(0)
    reduced = (mat.sum(1)[:, None, :]-mat)/(energy.sum(0)-energy)
    return full, reduced[1].max(1)-reduced[0].max(1)


def collect(log, raw, j, a):
    pos = [s.split()[2] for s in log if s.startswith(f'Trace {a} ')][j]
    entry, = [s.split() for s in log if s.startswith(f'Ranked {a} {pos} ')]
    words = tuple(map(int, entry[3:5]))
    offset, pairs, scores = 0, {}, {}
    for line in log:
        if line.startswith('Energy604 '):
            x = line.split()
            energy = np.array(list(map(float.fromhex, x[6:]))).reshape(-1, 3)
            assert int(x[4]) == 96 and len(energy)*96 == int(x[5])
        if line.startswith('Align604 '):
            x = line.split()
            w = int(x[3])
            if x[1:3] == [str(a), pos] and w in words:
                value = raw[offset:offset+energy.size].reshape(energy.shape)
                np.testing.assert_array_equal(pairs.setdefault(w, value), value)
                selected = energy
                scores[w] = list(map(float.fromhex, x[4:]))
            offset += energy.size
    assert offset == raw.size and set(words) == pairs.keys()
    mat = np.stack([pairs[w] for w in words])
    full, omit = gaps(mat, selected)
    np.testing.assert_allclose(full, [scores[w] for w in words], rtol=0, atol=1e-12)
    return words, mat, selected, full, omit


def report(root, d):
    exe = d/'omit604df'
    build(exe, observer)
    seen = []
    for order, level, _, _, r in roster(root):
        if level != -3:
            continue
        t, truth, records = r
        seed, row = t[0], (t, order)
        seen.append(seed)
        j = CALLS[seed]
        with patch.object(fragment604ac, 'args', arguments):
            base, _ = replay(d, d/'baseline', row)
            with TemporaryDirectory() as tmp, chdir(tmp):
                obs, log = replay(d, exe, row)
                raw = np.fromfile('intervals.bin', dtype=np.float64)
        assert obs == base and truth == base[1]
        assert list(obs[2][0]) == records[0][:5]+records[0][-1:]
        for a in (0, 1):
            words, mat, energy, full, omit = collect(log, raw, j, a)
            assert words[1] == pack(obs[2][a][-1], j)
            ref = pack(truth, j)
            errors = [(w^ref).bit_count() for w in words]
            if words[0] == words[1]:
                assert np.all(omit == 0)
                print(seed, j, a, errors, "unchanged, no override", flush=True)
                continue
            print(seed, j, a, errors, len(omit), (full[1]-full[0]).round(9).tolist(),
                  round(full[1].max()-full[0].max(), 9), int((omit <= 0).sum()),
                  round(omit.min(), 9), round(omit.max(), 9), flush=True)
            np.savez(d/f'df-{seed}-{a}.npz', mat=mat, energy=energy, errors=errors)
    assert seen == list(CALLS)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
