"""Reproduce marker sensitivity, including the negative noise control."""
from pathlib import Path
import json
import sys

from weight660 import CASES, require

# Each tuple contains payload errors and marker errors before trimming.
EXPECTED = [
    ((21,0),(26,1),(158,11)),
    ((18,2),(18,2),(199,19)),
    ((1,0),(6,0),(159,19)),
    ((4,0),(11,0),(161,14)),
]


def check(lines):
    for line,(_,seed,_),(wide,block,first) in zip(lines,CASES,EXPECTED,strict=True):
        r = json.loads(line)
        require(r['seed']==seed and r['same_eq'] and r['same_soft'],'input parity')
        require(r['onset']==r['stream']==[24120,254520],'acquisition')
        f,s = r['F'],r['S']
        require(f[:2]==[636,0] and s==[576,0,*f[2:4],f[3]] and
                18<f[2]<20 and 5.7<f[3]<6.1 and 4.5<f[4]<4.9,'weights')
        for tag in ['F636','F576','S576']:
            expected = [block if tag=='S576' else wide,block,block,first]
            require(r[tag]==[[a,b,-1 if b else 1920] for a,b in expected],tag)
    print('660 reproduced four matched cuts, one marker flip, no exact payload rescue')


if __name__=='__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
