# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66 intervention recount. Use the two verified archives without decoding again."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw61_audit import MODES
from cw64_audit import native, marker


def outcome(rows, msg, m):
    a, b = [v[0] for v in rows]
    ends = [a[2], a[3]]+[v[6] if v[4].startswith('prefix ') else v[3] for v in (a, b)]
    return ''.join(classify(z, msg, m) for z in ends)


def cost(rows, extra):
    (a, _), (b, log) = rows
    pos = int(not extra)
    cpu = sum(map(int, b[1].split()[pos:pos+2])) + int(log[-1].split()[1])
    obs = [next(v.split() for v in lines if v.startswith('observer ')) for lines in (a, b)]
    return cpu+int(obs[1][1]), max(int(v[2]) for v in obs)


def recount(root, results):
    pairs, seen, pins = Counter(), set(), set()
    for draw in (26144104, 26144204):
        t = Counter()
        for j, mode in enumerate(MODES):
            for i in (0, 1):
                n = draw+i
                p = root/f'{n}-{mode}'
                row = (p/'row.json').read_bytes()
                _, seed, m, arm, h, original = json.loads(row)
                meta, cpu, rows = json.loads((results/(p.name+'.json')).read_text())
                pins.add(meta[0])
                check(meta[1:3] == [sha256(row).hexdigest(), h] and meta[4] == arm
                      and h == sha256((p/'wave').read_bytes()).hexdigest()
                      and (n, mode) == (seed, m) and (i+j+int(draw == 26144204)) % 2 == arm
                      and h not in seen and len(pins) == 1, 'pair identity')
                seen.add(h)
                msg = bytes.fromhex(original[0][0][1].split()[0])
                old = outcome(original, msg, m)
                new = outcome(rows or original, msg, m)
                pairs[old, new] += 1
                expected = 'MMMM' if m in ('cut', 'partial', 'null', 'nullcw') else 'EEEE'
                check(new == expected and old == ('MMMM' if draw == 26144104 and m == 'combined'
                                                 else expected), 'outcome')
                t['native'] += int(original[0][0][1].split()[1])
                base, mem = cost(original, False)
                t['baseline'] += base
                t['fit'] += cpu
                t['peak'] = max(t['peak'], mem)
                enabled = m in ('third', 'combined', 'partial')
                check(enabled == bool(rows) == (meta[3] != h)
                      and enabled == bool(meta[5] and min(meta[5]) >= .25), 'activation')
                if rows:
                    extra, rss = cost(rows, True)
                    t['extra'] += extra
                    t['peak'] = max(t['peak'], rss)
                    for (a, _), (b, _) in zip(original, rows, strict=True):
                        w = native(b)
                        check(w[0] == native(a)[0] and a[0] == b[0], 'header or first word')
                        if m != 'partial':
                            check(len(w) == 4 and marker(w) == 8*len(msg) and
                                  b''.join(q.to_bytes(5, 'big') for q in w) ==
                                  (msg+bytes.fromhex('4b65a5b2')).ljust(20, bytes(1)), 'payload or fill')
        total = t['baseline']+t['fit']+t['extra']
        print(draw, dict(t), 'total', total, 'ratio', total/t['native'])
    check(len(seen) == len(list(results.iterdir())) == 40, 'coverage')
    print(dict(pairs))


if __name__ == '__main__':
    recount(Path(sys.argv[1]), Path(sys.argv[2]))
