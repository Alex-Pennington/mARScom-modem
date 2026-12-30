# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute the missing 604es endpoints without changing release logic."""
import json
from partition604er import kit, patch, NOISE, run, Path, sys, TemporaryDirectory
from separate604es import select, SELECTED
from fragment604ac import instrument
from shared604ad import word

MARKER = '4b65a5b2'


def build(exe):
    replace = kit.replace

    def edit(f, k, v):
        replace(f, k, NOISE if 'redraw(c.seed, 60410)' in v else v)
        if f.name == 'appd_walsh.h':
            with patch.object(kit, 'replace', replace):
                instrument(f)
    with patch.object(kit, 'replace', edit):
        kit.build(exe)


def collect(root, d):
    exe = d/'trace604et'
    build(exe)
    for order, _, (t, ref, records) in select(root):
        if t[0] not in (SELECTED[0], SELECTED[2]):
            continue
        for mask in ([0, 5, 7] if order == 1 else [0, 5]):
            with TemporaryDirectory() as tmp:
                row = (t, order+10*mask)
                control, buf = run(Path(tmp), d/'partition604er', *row)
                traced, log = run(Path(tmp), exe, *row)
            assert traced == control and log.startswith(buf) and len(log) > len(buf)
            assert ref == traced[0]
            if not mask:
                assert records[0][:5]+records[0][-1:] == control[1][0]
            trace = log[len(buf):].decode()
            print(t[0], mask, 'matched', flush=True)
            (d/f'et-{t[0]}-{mask}.json').write_text(json.dumps([ref, traced[1], trace]))



def damage(ref, j, stages):
    expected, full = word(ref + MARKER, j)
    _, payload = word(ref, j)
    marker = full ^ payload
    return tuple(tuple(((w ^ expected) & mask).bit_count() for w in stages)
                 for mask in (payload, marker))


def inspect(ref, arm, index, log):
    acq, ident, end, pos, blocks, out = arm
    assert acq and ident
    if end:
        assert pos == 4*len(out) == 4*len(ref)
    else:
        assert pos == -1 and 4*len(out) == blocks*40
    q = [s.split() for s in log.splitlines() if s.startswith(f'Quality {index} ')]
    rows = [s.split() for s in log.splitlines() if s.startswith(f'Trace {index} ')]
    assert blocks <= len(rows) <= len(q) <= len(rows)+1
    print('arm', index, 'end', pos, 'blocks', blocks)
    for j, line in enumerate(q):
        _, _, sample, quality, alt, released, pending = line
        assert j == int(released) + int(pending)
        if j >= len(rows):
            print(j, 'early stop', quality, pending)
            continue
        assert rows[j][2] == sample
        stages = tuple(map(int, rows[j][4:]))
        assert len(stages) == 3
        payload, marker = damage(ref, j, stages)
        state = 'released' if j < blocks else 'unreleased'
        if rows[j][3] == '1':
            assert j >= blocks and stages[0] != stages[-1]
            state = 'weak disagreement'
        if j < blocks:
            val, mask = word(out + (MARKER if end else ''), j)
            assert stages[-1] & mask == val
        if j == 6 or any(payload) or any(marker) or j >= blocks or pending == '1':
            print(j, state, 'quality', quality, 'alt', alt, 'pending', pending,
                  'payload', payload, 'marker', marker)


def report(d):
    for seed, mask in [(4802604, 0), (4802604, 5), (4802604, 7),
                       (4908437, 0), (4908437, 5)]:
        ref, arms, log = json.loads((d/f'et-{seed}-{mask}.json').read_text())
        print(seed, mask)
        for i, arm in enumerate(arms):
            inspect(ref, arm, i, log)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, folder = (Path(x).resolve() for x in sys.argv[1:])
    collect(root, folder)
    report(folder)
