# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the published four-lane index. Does not authenticate absent ZIPs."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

from payload_audit import block_errors, group
from pool_worker import score
from flat_receipts import MANIFEST, image, lanes, frozen, require, inspect

BUNDLES = {
    '39-arm64': '471774ac6a3cef2e616690ac6dc58bb9bed8a5c6d4baa63c8404fb772593c04c',
    '39-x86_64': '7eb0ad54aba5bf1bde3a0043db86b329d57a1bf5dd479bed69bc8875f8b03147',
    '34': '19f1d746c41fefde737674bc56593ad99e2c27a4182d6e3af4c1f954baebf8bb',
}


def review(files, lane, pin, tasks):
    doc = json.loads(files[lane+'/lineage.json'])
    require((doc['request'], doc['export_digest']) == pin and doc['label'] == lane, 'identity')
    rows = doc['tasks']
    index = {r['task']: r for r in rows}
    require(set(index) == tasks and len(rows) == len(tasks) == doc['accepted'], 'coverage')
    for k, n in [('key', 32), ('receipt_zip_sha256', 64)]:
        values = {r[k] for r in rows}
        require(len(values) == len(tasks) and all(re.fullmatch('[0-9a-f]{%d}' % n, v)
                                                  for v in values), k)
    arm = lane.endswith('arm64')
    arch = 'aarch64' if arm else 'x86_64'
    endpoint = lane.startswith('39')
    seeds = dict(frozen.roster(arch).keys()) if endpoint else {
        t: '4540999' if t == 'smoke' else t.split('-')[1] for t in tasks}
    for t, r in index.items():
        argv = ['/usr/bin/python3', '-I', 'pool_worker.py' if endpoint else 'worker.py',
                t, seeds[t], arch, '../attempt' if arm else '../work/attempt']
        require(r['argv'] == argv and r['arch'] == arch and r['exit'] == 0, 'task argv or exit')
        require(r['bundle'] == BUNDLES[lane if endpoint else '34'], 'bundle')
        require(sha256(files[lane+'/results/'+t+'.json']).hexdigest() == r['result_sha256'], 'result')
        require(all(type(r[k]) in (int, float) and math.isfinite(r[k]) and r[k] > 0
                    for k in ('started', 'finished', 'cpu_seconds', 'rss_kib'))
                and r['finished'] > r['started'], 'cost')
    if lane == '39-x86_64':
        require({t for t, r in index.items() if r['started'] < index['smoke']['started']}
                == {'batch-%04d' % i for i in range(18)}, 'carryover')
    if lane == '39-arm64':
        require(index['batch-0399']['exit'] == 0, 'successful retry')
    return dict(tasks=len(rows), cpu_hours=sum(r['cpu_seconds'] for r in rows)/3600,
                task_hours=sum(r['finished']-r['started'] for r in rows)/3600,
                accepted_span_hours=(max(r['finished'] for r in rows)-min(r['started'] for r in rows))/3600,
                peak_mib=max(r['rss_kib'] for r in rows)/1024)


def detail(files, lane, tasks):
    out = dict(damage={}, strong={}, guard=[], veto=Counter(), f4_losses=[], elapsed_s=[0, 0], omitted=Counter(), gains_by_snr=Counter())
    for name in sorted(tasks):
        rows = json.loads(files[lane+'/results/'+name+'.json'])
        if lane.startswith('34'):
            for r in rows:
                a, b = r['f4']['status'], r['f2']['status']
                if r['guard'] == 'veto':
                    out['veto'][a+'-'+b] += 1
                if a == 'exact' and b != 'exact':
                    out['f4_losses'].append((r['task'], b, r['guard']))
            out['guard'].extend((r['task'], r['f4']['status'], r['f2']['status'])
                                for r in rows if r['guard'] == 'wrong' and r['f4']['status'] != 'wrong')
            continue
        for row in rows[2]:
            t, truth, (a, b) = row
            g = group(t)
            if g == 'primary':
                if t[1] == -1 and t[4] == 2:
                    out['omitted'][score(row)] += 1
                for i, r in enumerate((a, b)):
                    out['elapsed_s'][i] += r[9] / 1e9
                if score(row)[::2] == 'WE':
                    out['gains_by_snr'][t[1]] += 1
            if g not in ('primary', 'strong') or score(row)[2] != 'W':
                continue
            if a[2:4] != b[2:4] or a[3] != len(truth)*4:
                continue
            blocks = {i: v[:2] for i, v in enumerate(block_errors(truth, a[-1], b[-1]))
                      if v[0] or v[1]}
            if g == 'strong':
                out['strong'][t[0]] = [blocks, a[5], b[5], a[-1] == b[-1]]
            elif any(not old and new for old, new in blocks.values()):
                out['damage'][t[0]] = blocks
    return out


def audit(root):
    files = image(root, MANIFEST)
    costs = {lane: review(files, lane, pin, tasks) for lane, pin, tasks in lanes()}
    result = inspect(root, reviewed=True)
    result['matches_local_summary'] = result['earlier'] == json.loads(
        Path(__file__).with_name('local-screen.json').read_text())
    return dict(costs=costs, analysis=result,
                detail={lane: detail(files, lane, tasks) for lane, _, tasks in lanes()})


if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
