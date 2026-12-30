# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen 603af paired screen. Run from scratch with only the specified binary."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from payload_audit import fixture


def cases():
    for i in range(12):
        sign = -1 if i>=8 or i%4<2 else 1
        cell = (2,0,450,2550) if 4<=i<8 else (1,0,300,2350)
        db = 8 if 8<=i<10 else -5 if i<8 and i%2 else -3
        yield [29123001+i,'short',db,75*sign,20*sign,*cell,'null' if i>=10 else 'dual',
               '20' if i%2 else '02',1+i%2]


def decision(kind,truth,row):
    if not row[2]:
        return 'M'
    exact = kind!='null' and row[:4]==[1,1,1,len(truth)*4] and row[-1]==truth
    return 'E' if exact else 'W'


def grade(kind,truth,old,new):
    pair = decision(kind,truth,old)+decision(kind,truth,new)
    clean = old[2:4]==new[2:4] and (pair in ('EE','WE','MM') or
            (pair=='WW' and old[-1]==new[-1]))
    if kind=='null':
        clean &= pair=='MM'
    if kind=='strong':
        clean &= pair=='EE'
    return pair,clean


def check(exe,d):
    cpu = [0,0]
    peak = 0
    weak = Counter()
    for i,args in enumerate(cases()):
        proc = subprocess.run(list(map(str,[exe,*args,'write',d/'wave'])),
                              capture_output=True,text=True,check=True,timeout=180)
        truth,*lines = proc.stdout.splitlines()
        assert fixture(args[0])==truth and ''.join(l[0] for l in lines)==args[-2]
        rows = []
        for j,line in enumerate(sorted(lines)):
            *values,payload = line.split(' ')
            row = [*map(int,values[1:]),payload]
            assert len(row)==14
            rows.append(row)
            cpu[j] += row[8]
            peak = max(peak,row[12])
        kind = 'weak' if i<8 else 'strong' if i<10 else 'null'
        pair,ok = grade(kind,truth,*rows)
        if kind=='weak':
            weak[pair]+=1
        print(args[0],kind,pair,'ends',[r[3] for r in rows],
              'calls edits vetoes',rows[1][5:8],
              'replacements',proc.stderr.count('Replace603 '),
              'same bytes',rows[0][-1]==rows[1][-1],flush=True)
        if not ok:
            print('reject')
            break
    else:
        print('weak',dict(weak),'pass' if weak['WE'] else 'inconclusive')
    print('CPU s',[v/1e9 for v in cpu],'shared peak KiB',peak)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        check(Path(sys.argv[1]).resolve(),Path(tmp))
