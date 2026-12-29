"""Compare block-local concentrations of wrong signs against known synthetic truth."""
from collections import Counter
import sys

from center813 import CASES
from shift812 import CASES as SHIFTED
from check802 import read, require, replay, signed
from check683 import branches


def profile(r,truth):
    b = r['blocks'][7]
    d = b['snapshot']
    require(len(truth)==1920 and d['truth']==truth[:810],'truth')
    replay(d)
    metrics = signed(d['soft'],d['truth'])
    state = 0
    check = []
    for bit in d['truth']:
        state,a,c = branches(state,bit)
        check.extend((a,c))
    require(metrics==[x*(1-2*v) for v,x in zip(check,d['soft'],strict=True)],'signs')
    require([i for i,(x,y) in enumerate(zip(d['emitted'],truth)) if x!=y]
            ==[i for block in r['blocks'] for i in block['bits'] if i<776],'release')
    h = r['stream']
    require(h['n']==240 and h['sequence']==1 and h['eom'] and len(r['blocks'])==22
            and h['ok']==all(v['passed'] for v in r['blocks'])
            and h['overlap_bit_errors']==sum(len(v['bits']) for v in r['blocks']),'stock')
    counts = tuple(sum(x<0 for x in metrics[i*180:(i+1)*180]) for i in (6,7,8))
    print(r['seed'],r['task'].split('/')[-1],counts,sum(counts),
          metrics[1080:].count(0),h['ok'],h['overlap_bit_errors'],round(b['margin'],6),r['whole']['ok'],r['whole']['overlap_bit_errors'])
    return counts


def check(center,prior):
    seen,payloads,groups = set(),{},{}
    clean = 0
    for source,cases,field in ((center,CASES,'truth813'),(prior,SHIFTED,'truth811')):
        for r,(task,seed) in zip(read(source),cases,strict=True):
            require((r['task'],r['seed'],r['label'])==(task,seed,'full') and r['pcm'] not in seen,
                    'identity')
            seen.add(r['pcm'])
            truth = r['blocks'][7][field]
            require(payloads.setdefault(seed,truth)==truth,'different payload')
            counts = profile(r,truth)
            side = 'early' if '812early-' in task else 'late' if '812late-' in task else 'center'
            if task.endswith('-noise'):
                groups[seed,side] = counts
            elif all(r[k]['shape']=='exact' and r[k]['ok'] for k in ('whole','stream')):
                clean += 1
    require(len(seen)==24 and len({tuple(x) for x in payloads.values()})==4,'inventory')
    results = Counter()
    for side,idx in [('early',0),('late',2)]:
        for seed in sorted(payloads):
            a,b = groups[seed,'center'],groups[seed,side]
            results[side] += int(b[1]<a[1] and b[idx]>a[idx])
            print(side,seed,'delta',tuple(y-x for x,y in zip(a,b)),sum(b)-sum(a))
    print('clean',clean,dict(results),'pass' if clean==12 and min(results.values())>=3 else 'fail')
    return clean,results


if __name__=='__main__':
    check(*sys.argv[1:])
