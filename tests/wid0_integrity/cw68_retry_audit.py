# SPDX-License-Identifier: GPL-3.0-or-later
"""CW68. Recount saved retry transitions and costs after verification."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw61_audit import MODES, noise
from cw64_audit import native, marker
from cw66_recount import cost, outcome


def audit(root, out):
    seen, tags, stats, transitions = set(), set(), Counter(), Counter()
    order = [(n+i, m, (k+i+j) % 2) for j, n in enumerate((26145104, 26145204))
             for k, m in enumerate(MODES) for i in ((1, 0) if m == 'combined' else (0, 1))]
    labels = [f'{n}-{m}' for n, m, _ in order]
    check({p.name for p in root.iterdir()} == set(labels), 'verified sources')
    names = {p.name for p in out.iterdir()}
    check(names and names == {u+'.json' for u in labels[:len(names)]}, 'retry prefix')
    trials = set()
    costs = Counter()
    for n, m, first in order[:len(names)]:
        p = root/f'{n}-{m}'
        raw = (p/'row.json').read_bytes()
        tag, seed, mode, arm, h, rows = json.loads(raw)
        tags.add(tag)
        check((seed, mode, arm) == (n, m, first) and h not in seen and len(tags) == 1
              and h == sha256((p/'wave').read_bytes()).hexdigest(), 'original')
        seen.add(h)
        (a, _), (b, _) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(b[1].split()[0] == msg.hex() and len(msg) == 15-n%2, 'truth')
        old = outcome(rows, msg, m)
        before, peak = cost(rows, False)
        costs['peak'] = max(costs['peak'], peak)
        costs['native'] += int(a[1].split()[1])
        costs['before'] += before
        if m.startswith('null'):
            stats.update(noise(a))
        (stamp, row_hash, y, strengths, attempt), elapsed, trial = json.loads(
            (out/(p.name+'.json')).read_text())
        trials.add(stamp)
        check(len(trials) == 1 and type(elapsed) is int and elapsed > 0, 'retry receipts')
        f = a[2].split()
        check(sha256(raw).hexdigest() == row_hash and
              attempt == (old == 'MMMM' and f[2] == '1' and f[4:10] == '1 0 1 7 17 1'.split())
              and bool(trial) == (y != h) == bool(strengths and min(strengths) >= .25), 'gate')
        stats['attempt'] += int(attempt)
        stats['active'] += int(bool(trial))
        costs['fit'] += elapsed
        new = outcome(trial or rows, msg, m)
        check('W' not in old+new and (not trial or old == 'MMMM')
              and (m not in ('partial', 'cut', 'null', 'nullcw') or new == 'MMMM'),
              'delivery or negative')
        transitions[m, old, new] += 1
        if trial:
            extra, rss = cost(trial, True)
            costs['peak'] = max(costs['peak'], rss)
            costs['retry'] += extra
            for (x, _), (v, _) in zip(rows, trial, strict=True):
                w = native(v)
                check(v[0] == x[0] and w[0] == native(x)[0], 'first word or header')
                if v[2].split()[10] == '1' and new[0] == 'E':
                    check(len(w) == 4 and marker(w) == 8*len(msg)
                          and b''.join(u.to_bytes(5, 'big') for u in w) ==
                          (msg+bytes.fromhex('4b65a5b2')).ljust(20, bytes(1)), 'ended word or fill')
            print('activation', n, m, old, new)
        if m == 'combined' and n % 2 == 0:
            total = costs['before']+costs['fit']+costs['retry']
            print('draw', n, dict(costs), total, total/costs['native'])
            check(2*total <= 3*costs['native'] and costs['peak'] <= 65536, 'cost')
            costs.clear()
    print('pairs', len(seen), dict(transitions), dict(stats), 'partial costs', dict(costs))
    check(len(seen) == 40 and not costs, 'incomplete')


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
