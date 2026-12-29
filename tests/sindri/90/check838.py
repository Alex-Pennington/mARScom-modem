"""Separate payload, block and score outcomes under matched input powers."""
from collections import Counter
import sys
from check837 import SEEDS,read,require


def check(path):
    keys = [(s,h,t) for s in SEEDS for h in (-6,6) for t in ('scaled','pure','replacement')]
    seen,groups = set(),{}
    for r,key in zip(read(path),keys,strict=True):
        require((r['seed'],r['shift'],r['arm'])==key and r['pcm'] not in seen,'identity')
        seen.add(r['pcm'])
        a,b = r['stock'],r['gain']
        pair = [int(x['ok'] and not x['errors']) for x in (a,b)]
        early = bool(r['hits']) and 0<=r['hits'][0]-252-key[1]<=2
        g = groups.setdefault(r['arm'],Counter())
        g.update(hits=int(early),stock=pair[0],trial=pair[1],gain=int(pair[0]<pair[1]),
                 loss=int(pair[0]>pair[1]),new=len(set(b['errors'])-set(a['errors'])),
                 wrong=int(b['ok'] and bool(b['errors'])),bad=len(b['passed']))
        print(key,early,(r['file'][0],len(r['file'][1])),
              [(x['ok'],len(x['errors']),x['passed'],x['failed'],round(float(x['q']),4))
               for x in (a,b)],len(set(b['errors'])-set(a['errors'])),
              len(set(a['errors'])^set(r['file'][1])))
    print({k:dict(v) for k,v in groups.items()})
    print('specific',groups['scaled']['hits']==4 and groups['replacement']['hits']==0)


if __name__=='__main__':
    check(sys.argv[1])
