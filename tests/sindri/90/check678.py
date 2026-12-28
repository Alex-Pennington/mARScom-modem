"""Bind station logs by seed process and arm order. Check content and extent separately."""
from pathlib import Path
import json
import random
import re
import sys

from window678 import SEEDS, ARMS, FS
from survey654 import unique, require, sha256


def check(path,logs):
    rows = [json.loads(line,object_pairs_hook=unique) for line in Path(path).read_text().splitlines()]
    require(len(rows)==len({r['pcm'] for r in rows})==len(SEEDS)*len(ARMS),'coverage')
    for i,seed in enumerate(SEEDS):
        log = (Path(logs)/str(i+1)).read_text()
        events = re.findall(r'decoded in [0-9.]+ s: 1200S, (\d+) bytes, [^\n]*?streamed, (\d+) blocks, (\d+) bytes delivered, (no EOM|EOM found)$',log,re.M)
        require(len(events)==len(ARMS) and 'dropped' not in log,'station records')
        truth = random.Random(seed).randbytes(360)
        for j,arm in enumerate(ARMS):
            r = rows[i*len(ARMS)+j]
            require((r['seed'],r['arm'])==(seed,arm),'order')
            n = 360 if arm=='full' else 180
            marked = arm in ('short','full')
            count,blocks,delivered,marker = events[j]
            require(int(count)==int(delivered)==n==r['n'] and int(blocks)==n//90
                    and (marker=='EOM found')==marked,'native log')
            require(r['window']==[r['on']-124800,r['off']+FS] and
                    0<=r['window'][0]<r['on']<r['off']<r['window'][1]<=r['frames'],'bounds')
            require(r['digest']==sha256(truth[:n]).hexdigest() and
                    r['modem']=='accepted' and r['last'],'acceptance')
            require(sum(b for _,b in r['chunks'])==n and r['chunks'][0][0]==1 and
                    r['chunks'][-1][0]==4 and all(o==3 for o,b in r['chunks'][1:-1]),'wire')
            expected_chunks = ([[1,90],[3,90],[4,0]] if arm=='legacy' else
                               [[1,90]]+[[3,90]]*(n//90-2)+[[4,90]])
            require(r['chunks']==expected_chunks,'packet sizes')
            require(r['live']==r['full']==['content ok',n,'checked' if marked else None],
                    'content comparison')
            expected = len(truth) if arm in ('full','cut') else len(truth)//2
            print(seed,arm,'missing',expected-n,'LAST bytes',r['chunks'][-1][1],
                  marker,r['window'],r['late_ms'])


if __name__=='__main__':
    check(*sys.argv[1:])
