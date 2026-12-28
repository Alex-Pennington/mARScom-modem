"""Bind 676 to the retained 675 clips by both original and attenuated PCM hashes."""
import sys
from check675 import audit, rows
from level676 import SEEDS, FRESH, ROSTER, MATCH
from survey654 import require


def check(path,prior):
    joined = {}
    for r in rows(prior):
        k = r['task'].split('-')[-1]
        if r['label']=='full' and k in ('clip','scaled','intact') and r['seed'] in SEEDS:
            require((r['seed'],k) not in joined,'duplicate control')
            joined[r['seed'],k] = r
    require(len(joined)==9,'prior arms')
    for (task,s),r in zip(ROSTER,rows(path),strict=True):
        require((r['task'],r['seed'],r['label'])==(task,s,'full'),'identity')
        joined[s,task.split('-')[-1]] = r
    require(len({r['pcm'] for r in joined.values()})==len(joined)==36,'distinct')
    for s in SEEDS+FRESH:
        for k in ('intact','clip','scaled')+MATCH:
            r = joined[s,k]
            t = audit(r)
            b = r['blocks'][7]
            v = b['level']
            if k=='intact':
                common = v[1:5],t['250']
            require(common==(v[1:5],t['250']),'support or history')
            if k=='scaled':
                target = v[0]
            if k in ('noise','pure'):
                require(abs(v[0]-target)<0.1,'matched level')
            if s in FRESH or k in MATCH:
                require(v[5:7]==[joined[s,j]['pcm'] for j in ('clip','scaled')]
                        and 0<v[7]<=4,'rounding witness')
            errors = [r[j]['overlap_bit_errors'] for j in ('whole','stream')]
            ok = [int(r[j]['ok']) for j in ('whole','stream')]
            print(s,k,round(v[0],2),v[1],round(b['margin'],4),b['mismatches'],
                  len(b['bits']),int(b['passed']),*errors,*ok)
    expected = {
        'scaled': [(3,3),(17,16),(18,19),(9,8),(38,38),(12,10)],
        'noise': [(20,20),(9,18),(17,17),(4,4),(42,41),(6,6)]}
    for (s,k),r in joined.items():
        accept = not (s==6760101 and k in ('clip','scaled','restored'))
        errors = expected.get(k,[(0,0)]*6)[(SEEDS+FRESH).index(s)]
        require(all((e['ok'],e['overlap_bit_errors'])==(accept,n)
                    for e,n in zip([r['whole'],r['stream']],errors,strict=True)), 'verdict')
        require(r['blocks'][7]['passed']==accept and
                len(r['blocks'][7]['bits'])==errors[1], 'early block')
    return joined


if __name__=='__main__':
    check(*sys.argv[1:])
