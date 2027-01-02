# SPDX-License-Identifier: GPL-3.0-or-later
"""CW70 deterministic receipt recount after verify, including an adverse final pair."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw61_audit import noise
from cw66_recount import outcome
from cw69_audit import inspect

LABELS = ('clean cut other null nullcw dual dip8 dip7 partial8 partial7 '
          'third8 third7 second8 second7 combined8 combined7').split()


def archive_order(names):
    seq = [(n+i, label, (d+k+i) % 2) for d, n in enumerate((26145904, 26146004))
           for k, label in enumerate(LABELS) for i in range(2)]
    seq = seq[:len(names)]
    check(names and names == {f'{n}-{label}' for n, label, _ in seq}, 'noncontiguous')
    return seq


def depth(deep, shallow, unmodified, noise_only):
    # Test the difference at the matched samples independent of the added sweeps.
    n = len(deep)
    check(n == len(shallow) and n in (26752, 31232)
          and deep[:19072] == shallow[:19072] and deep[24192:] == shallow[24192:],
          'unmatched depths')
    delta = 10**(-7/20)-10**(-8/20)
    changed = 0
    for i in range(5120):
        k = i+19072
        gain = min(96, i, 5119-i)/96
        difference = shallow[k]-deep[k]
        check(abs(difference-delta*gain*(unmodified[k]-noise_only[k])) < 1e-12, 'dose')
        changed += int(difference != 0.)
    check(changed > 0, 'identical partner')


def audit(root):
    names = {p.name for p in root.iterdir()}
    sequence = archive_order(names)
    tags, seen, payload, waves, cells = set(), set(), {}, {}, {}
    counts, paired, totals, ids, changes, cpu = (Counter() for _ in range(6))
    for j, (n, label, order) in enumerate(sequence, 1):
        p = root/f'{n}-{label}'
        tag, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        samples = (p/'wave').read_bytes()
        tags.add(tag)
        check((n, label, order) == (seed, mode, arm) and len(tags) == 1 and
              h not in seen and sha256(samples).hexdigest() == h, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[label] = array('d', samples)
        if label.endswith('7'):
            depth(w[label[:-1]+'8'], w[label], w['dual'], w['null'])
        if label == 'cut':
            check(w[label] == w['clean'][:24192], 'clean cut')
        if label.startswith('combined'):
            check(w[label][:26752] == w['partial'+label[-1]], 'partial')
        (a, _), (b, scan) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and payload.setdefault(n, msg) == msg and
              b[1].split()[0] == msg.hex(), 'truth')
        if n % 2:
            check(payload[n-1][:14] == msg, 'length twins')
        elif label == 'clean' and n == 26146004:
            check(payload[26145904][:14] != msg[:14], 'same draw')
        for i, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(i)], 'arm')
            header, = [v.split() for v in lines if v.startswith('observer ')]
            cpu['peak'] = max(cpu['peak'], int(header[2]))
        cpu.update(native=int(a[1].split()[1]), observer=int(header[1]),
                   cw49=sum(map(int, b[1].split()[1:3]))+int(scan[-1].split()[1]))
        m = label.rstrip('78')
        state = outcome(rows, msg, m)
        cells[n, label] = state
        group = ('positive' if m in ('clean', 'other') else 'noise' if m.startswith('null')
                 else 'cut' if m in ('cut', 'partial') else 'signal')
        counts[group, state] += 1
        for i, value in enumerate(state[1:], 1):
            paired[group, i, state[0]+value] += 1
        unsafe = state[-1] == 'W' or (state[0] == 'E' and state[-1] != 'E')
        if group == 'noise':
            ids.update(noise(a))
            for i, lines in enumerate((a, b)):
                ids[f'id{i}'] += int(lines[2].split()[4])
                ids[f'attempt{i}'] += int(lines[2].split()[9])
            unsafe |= bool(ids['id1'] or ids['attempt1'])
        if group == 'signal':
            stats, errors = inspect(a, msg)
            check((stats, errors) == inspect(b, msg), 'trace mismatch')
            totals.update(stats)
            unsafe |= bool(stats['unsafe'] or (stats['eligible'] and state[0] == 'E'))
            if label.endswith('7'):
                old = cells[n, m+'8']
                changes[old[0]+state[0]] += 1
                changes['joint_after_miss'] += int(old[0] == 'M' and stats['joint'])
            print(n, label, state, errors, 'prefix', a[4] if a[4].startswith('prefix ') else '-',
                  'trigger', stats['third_trigger'], 'unsafe', stats['unsafe'])
        else:
            unsafe |= state != ('EEEE' if group == 'positive' else 'MMMM')
        check(not unsafe or j == len(names), 'continued after stop')
        if j % 32 == 0 or j == len(names):
            ratio = (cpu['cw49']+cpu['observer'])/cpu['native']
            print('CPU', n-n%2, (j-1)%32+1, dict(cpu), ratio)
            check(cpu['peak'] <= 65536 and (j % 32 or ratio <= 1.5), 'cost')
            cpu.clear()
    print('verified', len(seen), 'of 64', dict(counts))
    print('paired signals', {str(k[1:]): v for k, v in paired.items() if k[0] == 'signal'})
    print('noise', dict(ids))
    print('depth', dict(changes))
    print('observations', dict(totals))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
