# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen matched-SNR diagnostic on four disjoint synthetic inputs."""
from coverage604ae import build, observe, kit
from shared604ad import word, cases, replay, Path, sys
from region604bz import prefix


def grade(t, r):
    acquired, identified, eom, pos, blocks, out = r
    if not eom:
        assert pos == -1
        return 'no-lock' if not acquired else 'no-ID' if not identified else 'missing'
    if not (acquired and identified and pos == 4*len(t) and len(out) == len(t)):
        return 'invalid'
    return 'exact' if t == out else 'wrong'


def examine(t, r, arm, log):
    kind = grade(t, r)
    n, errors = prefix(t, r[-1])
    print('arm', arm, kind, 'endpoint', r[3], 'blocks', r[4], 'prefix', n, errors, flush=True)
    if kind not in ('exact', 'wrong'):
        return
    rows = [x.split()[2:] for x in log if x.startswith(f'Trace {arm} ')]
    lists = {x.split()[2]: list(map(int, x.split()[5:])) for x in log
             if x.startswith(f'Ranked {arm} ')}
    assert len(rows) == r[4] and len(rows)*10 >= len(t)
    total = 0
    for j, (p, stopped, first, mid, winner) in enumerate(rows):
        target, mask = word(t, j)
        emitted, valid = word(r[-1], j)
        assert not int(stopped) and mask == valid and emitted == (int(winner) & mask)
        err = ((target^emitted)&mask).bit_count()
        total += err
        if not err:
            continue
        pool = lists.get(p)
        if pool:
            assert len(pool) == 1537 and int(mid) in pool
        stage = [((int(v)^target)&mask).bit_count() for v in (first, mid, winner)]
        distances = [min((target^v).bit_count() for v in pool[:k]) for k in (64, 1537)] if (
            pool and mask.bit_count() == 40) else None
        print('block', j, 'payload', mask.bit_count(), 'stage', stage, 'searched', bool(pool),
              'minimum distances', distances, flush=True)
    assert total == errors


def panel():
    for seed, source in enumerate((29126412, 29126415, 29126416, 29126417), 32126441):
        for level in (-4, 8):
            yield (seed, level, *dict(cases())[f'low-{source}'][2:])


def report(d):
    exe = d/'fresh604cs'
    build(exe, observe)
    seen = set()
    for row in panel():
        seed, level = row[:2]
        base, _ = replay(d, d/'baseline', row)
        obs, log = replay(d, exe, row)
        assert obs == base
        digest, t, arms = obs
        assert digest not in seen
        seen.add(digest)
        if level == -4:
            prior, expected = row, t
        else:
            assert prior[0] == seed and prior[2:] == row[2:] and expected == t
        print(seed, level, len(t)*4, flush=True)
        for a, r in enumerate(arms):
            examine(t, r, a, log)
        (d/f'cs-{seed}-{level}.log').write_text('\n'.join(log)+'\n')
    assert len(seen) == 8


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
