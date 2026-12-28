"""Exact checks for a baseline ambiguity. A pass is not a safe decoder."""
import json
from pathlib import Path
import sys

from prefix662 import SEEDS, require


def check(lines,fixed):
    for seed,line in zip(SEEDS,lines,strict=True):
        r = json.loads(line)
        require(r['seed']==seed and r['frames']==360240 and
                r['decodes']==(5 if fixed else 7),'inventory')
        for label,size in [('short',360),('long',720),('legacy',360)]:
            v = [size,1,int(label!='legacy'),1,1,int(size==360),0]
            count = size//90
            require(r[label]==[v,v,count,count,str(int(label!='legacy'))],'control')
        for stop in ('168000','167200'):
            p = r[stop]
            require(p['same_event'],'different receiver events')
            if fixed:
                require(p['changed_samples']==0 and p['first'] is None,'PCM mismatch')
            else:
                require(p['changed_samples']>0 and p['first']==24055,'normalization control')
            for label in ('short','long'):
                v = [360,1,0,0,int(label=='short'),1,0]
                require(p[label]==[v,v,4,3,'1'],'cut')
    print('fixed' if fixed else 'normalized','four matched pairs and six intact controls')


if __name__=='__main__':
    ordinary,fixed = sys.argv[1:]
    check(Path(ordinary).read_text().splitlines(),False)
    check(Path(fixed).read_text().splitlines(),True)
