# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge a first-pass agreement requirement on paired phase observations."""
from separate604es import FRESH, SEEDS, DW, SELECTED, image, MANIFEST, score, sha256
from phase604eu import json, np, Path, sys, choose, read, run, TemporaryDirectory

DISCOVERY = ((4802604, -5), (4802604, 8), (4908437, -5), (29126423, -3), (29126423, 8))


def select(root):
    files = image(root, MANIFEST)
    exclude = set(FRESH + SEEDS + DW + SELECTED)
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order == 1 or r[0][0] >= 4900016) and r[0][0] not in exclude
                and r[0][1] == -3 and r[0][4] == .5 and len(r[1]) >= 70
                and r[2][0][:4] == [1, 1, 1, 4*len(r[1])] and r[2][0][5] == 0]
        for label in ('WWW', 'EEE'):
            choices = [r for r in rows if score(r) == label]
            yield order, label, min(choices, key=lambda r: sha256(f'604ev-{r[0][0]}'.encode()).digest())


CHECKS = (4809789, 4808973, 4904431, 4907361)


def collect(root, d):
    cases = list(select(root))
    assert tuple(r[0][0] for _, _, r in cases) == CHECKS
    with TemporaryDirectory() as tmp:
        for order, label, (t, ref, arms) in cases:
            control, _ = run(Path(tmp), d/'baseline', t, order)
            result, raw = run(Path(tmp), d/'archive604de', t, order)
            assert control == result and result[0] == ref
            assert result[1][0] == arms[0][:5]+arms[0][-1:]
            print(t[0], label, [a[:5] for a in result[1]], flush=True)
            lines = [s for s in raw.decode().splitlines()
                     if s.startswith(('Training ', 'Soft ', 'Trace ', 'Quality '))]
            (d/f'eu-{t[0]}-{t[1]}.json').write_text(json.dumps([ref, result[1], lines]))



def accept(delta, first, final):
    return delta > 1e-9 and first == final[1] and final[0] != final[1]


def assess(d, seed, level):
    _, arms, log = json.loads((d/f'eu-{seed}-{level}.json').read_text())
    first = [int(s.split()[4]) for s in log if s.startswith('Trace 0 ')]
    counts = np.zeros(7, int)
    for j, pair, final, t, mask in read(d, seed, level):
        _, delta = choose(pair)
        a, b = final
        take = accept(delta, first[j], final)
        out = b if take else a
        before, after = (a ^ t) & mask, (out ^ t) & mask
        counts += [1, a != b, take, before.bit_count(), after.bit_count(),
                   (after & ~before).bit_count(), int(bool(after and after != before))]
        if take:
            print('switch', seed, level, j, before.bit_count(), after.bit_count())
    assert counts[0] == arms[0][4]
    print(seed, level, counts.tolist())
    return counts


def report(d):
    for group in (DISCOVERY, [(s, -3) for s in CHECKS]):
        print('words/differ/take/bits before/after/new/changed wrong')
        print(np.sum([assess(d, *case) for case in group], axis=0))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, folder = (Path(x).resolve() for x in sys.argv[1:])
    collect(root, folder)
    report(folder)
