"""Check the frozen counts without applying a gate to the decoder."""
import json
from pathlib import Path
import sys

from local664 import CASES
from stress664 import ARMS, LEVELS, SEEDS
from survey654 import require


def check(ordinary,local):
    inventory = [(f'noise/{m}/hold664-{sd}',s,k) for m,s in SEEDS for sd in LEVELS for k in ARMS]
    require(len({r['pcm'] for r in ordinary+local})==26,'PCM inventory')
    flagged = []
    early = [0,0]
    for subset,rows,keys in [(0,ordinary,inventory),(1,local,[(t,s,'full') for t,s in CASES])]:
        for i,(r,key) in enumerate(zip(rows,keys,strict=True)):
            require((r['task'],r['seed'],r['label'])==key,'enrollment')
            for side in ('whole','stream'):
                e = r[side]
                require(e['shape']=='exact' and e['ok'] and e['sequence'] and e['n']==240,'valid')
            threshold = 3 if '/150S/' in key[0] else 59
            if subset:
                b = r['blocks'][7]
                require(b['nonzero']==180 and b['decided']==776 and
                        b['mismatches']==[0,0,0,4,11,0,0,0,1,8][i],'localized disagreement')
                require((r['over']>0)==(i%5!=0),'clipping')
            for j,b in enumerate(r['blocks']):
                require(b['passed'] and b['before_finish'] and not b['wrong'] and
                        b['mismatches']>=0,'valid early control')
                early[subset]+=1
                if b['mismatches']>=threshold:
                    flagged.append((r['seed'],int(key[0].split('-')[-1]),j))
    require(early==[264,220] and flagged==[(6640301,26000,7),(6640301,32000,7),
                                          (6640302,32000,7)],'counterexamples')
    print('664: all 26 controls exact per path, three false flags in 150S block 7')


if __name__=='__main__':
    check(*[list(map(json.loads,Path(p).read_text().splitlines())) for p in sys.argv[1:]])
