"""Count bad overlapping bytes by emitted record, independently of final status."""
import sys
from split839 import SEEDS,ARMS,require
from check683 import read


def check(path,seeds=SEEDS,shifts=(-18,18)):
    seen = set()
    roster = [(s,h,t) for s in seeds for h in shifts for t in ARMS]
    for r,key in zip(read(path),roster,strict=True):
        require((r['seed'],r['shift'],r['arm'])==key and r['pcm'] not in seen,'input')
        seen.add(r['pcm'])
        first = 6 if key[1]<0 else 7
        def score(v):
            bad = {j//8 for j in v['errors']}
            blocks = [i for i in range(22) if any(i*90//8<=b<(i+1)*90//8 for b in bad)]
            require([i for i in blocks if i not in v['failed']]==v['passed'],'records')
            require(all(f==.5 for q,f in v['gates']),'floors')
            return (v['ok'],len(v['errors']),min(bad,default=None),v['failed'],v['passed'],
                    [round(q,4) for q,f in v['gates'][first:first+2]])
        print(*key,(r['file'][0],len(r['file'][1])),score(r['stock']),score(r['gain']))


if __name__=='__main__':
    check(sys.argv[1])
