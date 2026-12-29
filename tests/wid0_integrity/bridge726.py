# SPDX-License-Identifier: GPL-3.0-or-later
"""Private aggregate diagnosis of verified #39 snapshots. Never adjudicates acceptance."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import pool_gate as frozen
from payload_audit import count, fixture, group
from pool_worker import score

# Controller comment 8020589229. These identify the final exports, not the first queues.
PINS = {
    'aarch64': ('1797937986617265974-5b62a1cffd6c',
                '3c7692b741ec6a42019afeae7d723a3df2b26829927854193b9a2b4428607ed7'),
    'x86_64': ('1797937986260701216-dab1de69df6b',
               '7dd22a892905d007160d5d6a4b4389701c5a697f87ca86712c36f792ca5a76a8'),
}
FIELDS = ('acquired', 'identified', 'eom', 'end_bit', 'blocks', 'calls',
          'proposed', 'blocked', 'payload')
SHARED = set(range(5000000, 5000144))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_digest(lines, arch):
    digest = sha256(('\n'.join(sorted(lines))+'\n').encode()).hexdigest()
    require(digest == PINS[arch][1], 'final request export digest mismatch')


def snapshot(root, arch, dest):
    # One byte image for gate, roster and diagnostics. Never rewrite the input.
    expected = {name for name, _ in frozen.roster(arch)}
    names = {p.parent.name for p in root.glob('*/result.json')}
    require(names == expected and len(names) == 709, 'unexpected task roster')
    lines = []
    for name in sorted(expected):
        path = root / name / 'result.json'
        require(not path.parent.is_symlink() and not path.is_symlink() and path.is_file(),
                'expected regular receipt')
        data = path.read_bytes()
        lines.append(name+' '+sha256(data).hexdigest())
        (dest/name).mkdir(parents=True)
        (dest/name/'result.json').write_bytes(data)
    check_digest(lines, arch)


def locked(row):
    stock, predictive = row[2]
    return predictive if stock[2:4] == predictive[2:4] else stock


def compare(arm, x86, expected_diff):
    require(set(arm) == set(x86) == SHARED, 'shared IDs')
    first, any_field, results = Counter(), Counter(), Counter()
    transitions = {k: Counter() for k in ('stock', 'predictive', 'locked')}
    differences = set()
    for seed in sorted(SHARED):
        a, b = arm[seed], x86[seed]
        require(a[0] == b[0] and a[0][0] == seed, 'unpaired channel')
        require(a[1] == b[1] == fixture(seed), 'unpaired reference payload')
        ca, cb = score(a), score(b)
        results['outcome_triplet_diff'] += ca != cb
        results['arm_stock_exact_only'] += ca[0] == 'E' and cb[0] != 'E'
        results['x86_stock_exact_only'] += cb[0] == 'E' and ca[0] != 'E'
        gains = [c[0] != 'E' and c[2] == 'E' for c in (ca, cb)]
        results['same_seed_gain'] += all(gains)
        results['different_stock_to_locked'] += ca[::2] != cb[::2]
        results['one_sided_gain'] += gains[0] != gains[1]
        changed = []
        for i, name in enumerate(transitions):
            transitions[name][ca[i]+cb[i]] += 1
            u, v = (a[2][i], b[2][i]) if i < 2 else (locked(a), locked(b))
            if i < 2:
                # Match pool_report.normalized. Resource costs are not decisions.
                fields = [name+'.'+f for f, l, r in zip(FIELDS, u[:8]+[u[-1]], v[:8]+[v[-1]],
                                                       strict=True) if l != r]
                any_field.update(fields)
                changed.extend(fields)
            if ca[i] == cb[i] == 'W':
                if not (u[1] and v[1] and u[3] == v[3] == 4*len(a[1])):
                    results[name+'_wrong_unaligned'] += 1
                elif u[-1] != v[-1]:
                    results[name+'_wrong_payload_diff'] += 1
                    results[name+'_wrong_bits_apart'] += (int(u[-1], 16) ^ int(v[-1], 16)).bit_count()
        if changed:
            differences.add(seed)
            first[changed[0]] += 1
            results['different_fields_same_outcome'] += ca == cb
    require(sorted(differences) == sorted(expected_diff), 'frozen bridge comparison disagrees')
    return dict(n=len(arm), different=len(differences), first_field=first, fields=any_field,
                arm_to_x86=transitions, counts=results)


def groups(root, arch):
    # The frozen gate has already verified all receipts in this private copy.
    bridge, subsets, lines = {}, defaultdict(list), []
    damage = defaultdict(Counter)
    for name, _ in frozen.roster(arch):
        data = (root/name/'result.json').read_bytes()
        lines.append(name+' '+sha256(data).hexdigest())
        task, machine, rows = json.loads(data)
        require((task, machine) == (name, arch), 'task identity')
        for row in rows:
            t = row[0]
            kind = group(t)
            stats = damage[kind]
            count(row, stats)  # Also checks the deterministic truth for every row.
            if score(row)[::2] == 'EW':
                a, p = row[2]
                require(a[3] == p[3] == len(row[1])*4, 'unaligned locked loss')
                stats['lost_exact_bits'] += (int(a[-1], 16) ^ int(p[-1], 16)).bit_count()
            if kind == 'bridge':
                require(t[0] not in bridge, 'duplicate bridge')
                bridge[t[0]] = row
            else:
                subsets[kind].append(row)
    check_digest(lines, arch)
    counts = dict(primary=10368, strong=432, single=288, null=96, smoke=1)
    if arch == 'x86_64':
        counts.update(primary=10352, pilot=16)
    require({k: len(v) for k, v in subsets.items()} == counts, 'nonbridge coverage')
    subsets['bridge'] = list(bridge.values())
    return bridge, {k: frozen.summary(v) for k, v in subsets.items()}, damage


def diagnose(arm, x86):
    with TemporaryDirectory(prefix='wid0-bridge-') as d:
        left, right = Path(d)/'arm', Path(d)/'x86'
        snapshot(Path(arm), 'aarch64', left)
        snapshot(Path(x86), 'x86_64', right)
        verdict = frozen.gate(left, right)
        report = verdict['report']
        result = dict(frozen_screen_pass=verdict['screen_pass'], checks=verdict['checks'],
                      primary=report['combined']['primary'])
        bridges = []
        lanes = [(left, 'aarch64', 'arm', 'arm64'), (right, 'x86_64', 'x86', 'x86_64')]
        for root, arch, audit, key in lanes:
            request, digest = PINS[arch]
            require(verdict[audit]['digest'] == digest, 'snapshot changed')
            bridge, subsets, damage = groups(root, arch)
            require(subsets['primary'] == report[key]['primary'], 'primary partition')
            bridges.append(bridge)
            result[key] = dict(request=request, tasks=verdict[audit]['tasks'],
                               groups=subsets, stock_to_locked=damage)
        result['bridge'] = compare(*bridges, report['bridge_differences'])
        return result


def omitted_table(body, omitted):
    """Only the public table as reviewed. Reconcile any edits before reuse."""
    start = body.index('type,snr_db,')
    lines = body[start:].split('```', 1)[0].strip().splitlines()
    digest = sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    require(digest == '59283fec0bb298a897eb3a9a8e8f49a7723b739d270c4ee1a368e5256f40a97d',
            'review changed public table')
    cells = {(mode, str(n), str(delay), str(db), str(lo), str(hi), str(offset))
             for n, offset, _, delay, db, lo, hi, mode in omitted}
    totals = {'arm': Counter(), 'x86': Counter()}
    for row in csv.DictReader(lines):
        key = tuple(row[k] for k in ('type', 'snr_db', 'delay_ms', 'power_db',
                                    'low_hz', 'high_hz', 'offset_hz'))
        if key in cells:
            cells.remove(key)
            for arch, counts in totals.items():
                counts.update({k.split('_')[1]: int(v) for k, v in row.items()
                               if k.startswith(arch+'_')})
    require(not cells and all(c.total() == 64*len(omitted) for c in totals.values()),
            'omitted settings coverage')
    return totals


def coverage(body=None):
    """Frozen settings only. Neither receivers nor exports are needed."""
    def design(machine):
        return [row for batch in frozen.roster(machine).values() for row in batch]

    rows = design('aarch64')
    bridge = [t for t in rows if group(t) == 'bridge']
    require(bridge == [t for t in design('x86_64') if group(t) == 'bridge'],
            'different bridge designs')
    require({t[0] for t in bridge} == SHARED and len(bridge) == 144, 'bridge size')
    primary = {tuple(t[1:-1]) for t in rows if group(t) == 'primary'}
    shared = {tuple(t[1:-1]) for t in bridge}
    omitted = primary - shared
    loss, = [t for t in rows if t[0] == 4806902]
    stats = dict(primary_cells=len(primary), bridge_cells=len(shared),
                 missing_cells=len(omitted), missing_snr_delay=sorted({(t[0], t[3]) for t in omitted}),
                 by_snr=Counter(t[1] for t in bridge),
                 order_by_offset=sorted({(t[2], t[-1]) for t in bridge}),
                 same_settings_as_loss=[t[0] for t in bridge if t[1:] == loss[1:]])
    if body is not None:
        stats['controller_omitted_primary'] = omitted_table(body, omitted)
    return stats


if __name__ == '__main__':
    if sys.argv[1:2] == ['--design'] and len(sys.argv) in (2, 3):
        body = Path(sys.argv[2]).read_text() if len(sys.argv) == 3 else None
        print(json.dumps(coverage(body), indent=2, sort_keys=True))
        sys.exit(0)
    if len(sys.argv) != 3:
        sys.exit('supply privately verified ARM_EXPORT and X86_EXPORT in that order')
    try:
        summary = diagnose(*sys.argv[1:])
    except Exception as exc:
        sys.exit('No report. Check private inputs, final request pins and gate ('+
                 type(exc).__name__+').')
    print(json.dumps(summary, indent=2, sort_keys=True))
