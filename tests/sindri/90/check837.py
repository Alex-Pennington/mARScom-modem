"""Use only the first complete observations, with the stated trailing denominator."""
from low837 import SEEDS, ARMS, STOP, require
from check683 import read
import sys


def low(frames):
    require(len(frames)==STOP and all(a<=j<b and v>0 for j,(a,b,v) in
                                     enumerate(frames)),'frame order')
    p = [v for _,_,v in frames]
    ratios = {j:36*p[j]/sum(p[j-36:j]) for j in range(36,STOP)}
    return [j for j in range(37,STOP) if max(ratios[j-1],ratios[j])<.5]


def check(path):
    seen = set()
    roster = [(s,t,h) for s in SEEDS for t,h in ARMS]
    failures = 0
    for r,key in zip(read(path),roster,strict=True):
        require((r['seed'],r['arm'],r['shift'])==key and r['pcm'] not in seen,'identity')
        seen.add(r['pcm'])
        hits = low(r['frames'])
        onset = 252+key[2]
        passed = (bool(hits) and onset<=hits[0]<onset+3) if key[1]=='scaled' else not hits
        failures += int(not passed)
        print(*key, min(hits,default=None),max(hits,default=None),len(hits),
              r['frames'][hits[0]][0]-onset if hits else None,
              r['stream'],r['file'],r['failed'],passed)
    print('failed',failures)


if __name__=='__main__':
    check(sys.argv[1])
