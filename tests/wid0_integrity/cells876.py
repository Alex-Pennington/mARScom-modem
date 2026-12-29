# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare #39 cells after private provenance review. Keep all output private."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from bridge726 import (PINS, check_digest, coverage, fixture, frozen, group,
                       locked, require, score, snapshot)
from strong874 import LANES


def key(t):
    _, snr, hz, _, delay, db, lo, hi, mode, _ = t
    return tuple(map(str, (mode,snr,delay,db,lo,hi,hz)))


def counted(t):
    return group(t) not in ('pilot','bridge','smoke')


def plan(arch):
    return Counter(key(t) for rows in frozen.roster(arch).values() for t in rows if counted(t))


def expected(body):
    coverage(body)  # exact public CSV digest before parsing
    lines = body[body.index('type,snr_db,'):].split('```', 1)[0].strip().splitlines()
    cells = {arch:{} for arch in LANES.values()}
    for row in csv.DictReader(lines):
        k = tuple(row[f] for f in ('type','snr_db','delay_ms','power_db','low_hz','high_hz','offset_hz'))
        for lane, arch in LANES.items():
            c = Counter({field.split('_')[1]:int(v) for field,v in row.items()
                         if field.startswith(lane+'_')})
            require(k not in cells[arch] and min(c.values()) >= 0, 'invalid public cell')
            cells[arch][k] = c
    for arch, rows in cells.items():
        require(len(rows) == 240 and plan(arch) == {k:c.total() for k,c in rows.items()},
                'wrong public denominators')
    return cells


def damage(ref, arm):
    if not arm[1]:
        return {'kind':'unidentified'}
    if arm[3] != 4*len(ref):
        return {'kind':'wrong endpoint', 'end_bits':arm[3]}
    require(len(ref) == len(arm[-1]), 'payload length')
    return {'kind':'aligned', 'bit_errors':(int(ref,16) ^ int(arm[-1],16)).bit_count()}


def compare(root, arch, cells):
    actual = defaultdict(Counter)
    lines, wrong = [], []
    for (task,_), design in frozen.roster(arch).items():
        raw = (root/task/'result.json').read_bytes()
        lines.append(task+' '+sha256(raw).hexdigest())
        name, machine, rows = json.loads(raw)
        require((name,machine) == (task,arch) and [r[0] for r in rows] == design, 'task rows')
        for i,row in enumerate(rows):
            t,ref,(a,p) = row
            require(ref == fixture(t[0]), 'transmit reference')
            if not counted(t):
                continue
            code = score(row)
            actual[key(t)][code] += 1
            if group(t) == 'strong' and 'W' in code:
                require(code == 'WWW', 'strong transition')
                l = locked(row)
                wrong.append(dict(task=task, slot=i, seed=t[0], order=t[-1],
                                  truth_bytes=len(ref)//2, stock=damage(ref,a),
                                  predictive=damage(ref,p), endpoint=damage(ref,l),
                                  stock_P_same_bytes=a[-1] == p[-1],
                                  stock_L_same_bytes=a[-1] == l[-1]))
    check_digest(lines,arch)
    require(dict(actual) == cells, 'public transitions disagree')
    return wrong


def audit(public, arm, x86):
    with TemporaryDirectory(prefix='wid0-cells-') as tmp:
        roots = [Path(tmp)/lane for lane in LANES]
        for root, arch, src in zip(roots,LANES.values(),(arm,x86),strict=True):
            snapshot(Path(src),arch,root)
        v = frozen.gate(*roots)
        result = dict(frozen_screen=v['screen_pass'], checks=v['checks'])
        for root,(lane,arch) in zip(roots,LANES.items(),strict=True):
            request, digest = PINS[arch]
            require(v[lane]['digest'] == digest and v[lane]['tasks'] == 709, 'gate identity')
            wrong = compare(root,arch,public[arch])
            result[lane] = dict(expected_request=request, cells=len(public[arch]), strong_wrong=wrong)
        return result


if __name__ == '__main__':
    public = expected(Path(sys.argv[1]).read_text())
    if len(sys.argv) == 2:
        for arch, cells in public.items():
            print(arch, len(cells), sum(c.total() for c in cells.values()))
    else:
        print(json.dumps(audit(public,*sys.argv[2:]),indent=2))
