"""Recompute the stock 150S block gate from linear frame SNRs only."""
import math
import sys

from check675 import audit, rows
from gate677 import ROSTER, SEEDS
from survey654 import require


def equivalent(errors):
    # Invert the BPSK repetition-4 error function in dB.
    mean = sum(errors)/len(errors)
    lo,hi = -20.,40.
    for _ in range(55):
        mid = (lo+hi)/2
        if .5*math.erfc(math.sqrt(4*10**(mid/10))) > mean:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def score(b):
    dfe,reps,start,end,*sn = b['scores']
    require((dfe,reps,start,end,len(sn))==(1,4,252,288,36),'mode')
    require(sn[-2:]==[-1,-1] and all(math.isfinite(x) and x>=0 for x in sn[:-2]),'probes')
    errors = sorted(.5*math.erfc(math.sqrt(4*x)) for x in sn[:-2])
    full,trim = equivalent(errors),equivalent(errors[:26])-3.25
    require(abs(max(full,trim)-.5-b['margin'])<1e-5,'stock margin')
    require(b['span']>=0 and b['passed']==(max(full,trim)>=.5),'stock pass')
    return full,trim


def check(path,prior):
    old = {r['pcm']:r for r in rows(prior)}
    results = rows(path)
    require(len({r['pcm'] for r in results})==len(ROSTER),'unique')
    for (task,s),r in zip(ROSTER,results,strict=True):
        require((r['task'],r['seed'],r['label'])==(task,s,'full'),'roster')
        k = task.split('-')[-1]
        t = audit(r)
        b = r['blocks'][7]
        full,trim = score(b)
        v = b['level']
        if k=='pure':
            reference = v,t['250']
        require(abs(v[0]-reference[0][0])<.1 and v[1:]==reference[0][1:]
                and t['250']==reference[1],'matching')
        if s in SEEDS[:2] and k!='replacement':
            z = old[r['pcm']]
            require(z['seed']==s and z['task'].endswith('-'+k) and
                    all(r[j]==z[j] for j in ('whole','stream')) and
                    all(all(y[j]==v for j,v in x.items()) for x,y in
                        zip(z['blocks'],r['blocks'],strict=True)), '676 drift')
        print(s,k,round(v[0],2),round(full,5),round(trim,5),
              len(b['bits']),int(b['passed']),b['mismatches'],
              *(str(e['overlap_bit_errors'])+'/'+str(int(e['ok']))
                for e in [r['whole'],r['stream']]))
    for i,r in enumerate(results):
        k = i%3
        b = r['blocks'][7]
        full,trim = score(b)
        expected = [(0,0),[(20,20),(4,4),(7,7),(5,5)][i//3],
                    [(45,46),(44,46),(51,52),(46,45)][i//3]][k]
        require(all((e['ok'],e['overlap_bit_errors'])==(k!=2,n)
                    for e,n in zip([r['whole'],r['stream']],expected,strict=True)), 'errors')
        require(len(b['bits'])==expected[1] and b['passed']==(k!=2) and
                (full>=.5)==(k!=2) and (trim>=.5)==(k==0),'branch attribution')
    return results


if __name__=='__main__':
    check(*sys.argv[1:])
