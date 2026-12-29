"""Test one fixed block boundary against paired early and late impairments."""
from collections import Counter, defaultdict
import math
import sys

from shift812 import CASES, STARTS
from check810 import read, replay, require, decode, changes, marker


def check(rows):
    pcm, payloads = set(), {}
    stats = defaultdict(Counter)
    for row,(task,seed) in zip(rows,CASES,strict=True):
        require((row['task'],row['seed'],row['label'])==(task,seed,'full'),'identity')
        require(row['pcm'] not in pcm,'duplicate input')
        pcm.add(row['pcm'])
        b = row['blocks'][7]
        d,truth = b['snapshot'],b['truth811']
        require(len(truth)==1920 and truth[:810]==d['truth'] and
                payloads.setdefault(seed,truth)==truth,'truth')
        replay(d)
        adaptive,fixed,db = b['onset811'],b['fixed811'],b['db811']
        require(len(adaptive)==len(fixed)==len(db)==4 and all(len(v)==24
                and all(map(math.isfinite,v)) for v in db),'arms')
        require(all(len(v)==4320 and all(type(x)==int and -127<=x<=127 for x in v)
                    for v in adaptive+fixed),'metrics')
        require(adaptive[0]==fixed[0] and adaptive[0][:1620]==d['soft'],'native')
        old = decode(adaptive[0])
        before = changes(old[:1920],truth)
        h = row['stream']
        require(marker(old)==1920 and old[:776]==d['emitted'] and len(row['blocks'])==22
                and sorted(before)==[i for v in row['blocks'] for i in v['bits']]
                and h['overlap_bit_errors']==len(before) and h['n']==240 and h['sequence']==1
                and h['eom'] and h['ok']==all(v['passed'] for v in row['blocks']),'stock')
        side = 'early' if '812early-' in task else 'late'
        arm = task.split('-')[-1]
        results = []
        for j,start in enumerate(STARTS,1):
            n = start//36
            u,v = adaptive[j],fixed[j]
            require(u[:180*n]==v[:180*n]==adaptive[0][:180*n] and db[0][:n]==db[j][:n],
                    'prefix')
            out = decode(u)
            after = changes(out[:1920],truth)
            static = out if u==v else decode(v)
            moved = marker(out)!=1920
            s = stats[start,side,arm]
            s.update(n=1,stock_errors=len(before),wrong_accept=int(bool(before) and h['ok']),
                     rejected=int(not h['ok']),trial_errors=len(after),new=len(after-before),
                     gain=int(bool(before) and not after and not moved),
                     loss=int(not before and bool(after or moved)),
                     shifted=int(moved),weight_changes=int(static[:1920]!=out[:1920]
                                                         or marker(static)!=marker(out)))
            results.append((len(after),len(after-before),marker(out)))
        print(seed,side,arm,h['ok'],len(before),results)
    require(len(pcm)==16 and len({tuple(v) for v in payloads.values()})==4,'coverage')
    for key,c in sorted(stats.items()):
        require(c['n']==4,'count')
        print(*key,dict(c))
    passed = True
    for side in ('early','late'):
        for arm in ('noise','pure'):
            c = stats[252,side,arm]
            if any(c[k] for k in ('trial_errors','new','loss','shifted')):
                passed = False
            if arm=='noise' and not c['gain']:
                passed = False
            if arm=='pure' and (c['stock_errors'] or c['rejected']):
                passed = False
    print('frame 252 diagnostic:', 'pass' if passed else 'fail')
    return stats


if __name__=='__main__':
    check(read(sys.argv[1]))
