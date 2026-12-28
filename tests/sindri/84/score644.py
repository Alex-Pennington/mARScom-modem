"""Run replay644 on each capture. Score payload and EOM only after replay."""
import json
import math
from pathlib import Path
import subprocess
import sys

from adverse629 import bits, scan
from inversion642 import distance, require
from stage643 import TAGS

FRESH = tuple(f'h{j}_{level}' for j in (1,2) for level in (None,-2,-1.75))
ARMS = ('native','early','late','empty','align','sham','flip','step','alignedstep')


def score(out, tag):
    d = out/tag
    lines = (d/'v').read_text().splitlines()
    end, = [x.split() for x in lines if x.startswith('END ')]
    align, = [x.split() for x in lines if x.startswith('ALIGN ')]
    require('DFE 288 4 0' in lines, 'configuration')
    offset = next(x.split()[1] for x in lines if x.startswith('OFFSET '))
    run = subprocess.run([str(out/'replay'), str(d/'v'),end[4],offset],
                         check=True, text=True, stdout=subprocess.PIPE)
    replay = {k:list(map(float,v)) for k,*v in map(str.split,run.stdout.splitlines())}
    require(set(replay)=={'fit','fixed',*ARMS}, 'arm inventory')
    truth = (d/'payload').read_bytes()
    message = (d/'s.whole.bin').read_bytes()
    a = replay.pop('fixed')
    angles = [round(math.degrees(math.atan2(y,x)),2) for x,y in zip(a[::2],a[1::2])]
    record = dict(tag=tag, success=int(end[3]), exact=message==truth, size=len(message),
                  start=int(align[1])+9600*int(end[9])+int(align[3]), slope=float(align[5]),
                  fit=replay.pop('fit'), fixed=a, angle=angles, arms={})
    for arm in ARMS:
        v = replay[arm]
        require(len(v)==12 and all(map(math.isfinite,v)), 'scores')
        r = dict(offset=int(v[0]), q=v[1], ctx=v[2:4], raw=v[4:8], eq=v[8:10], spans=v[10:])
        if arm not in ('early','late'):
            prefix = (d/('v.644-'+arm)).read_bytes()
            require(len(prefix)==204, 'prefix')
            r.update(errors=distance(prefix[:200],truth), first=scan(bits(prefix)),
                     marker_errors=distance(prefix[200:],bytes.fromhex('d2a6a54d')))
        record['arms'][arm]=r
    return record


if __name__=='__main__':
    out = Path(sys.argv[1]).resolve()
    for tag in TAGS+FRESH:
        print(json.dumps(score(out,tag)), flush=True)
