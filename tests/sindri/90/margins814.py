"""Measure retained confidence and test full-prefix traceback on identical metrics."""
import sys
from collections import Counter

from check813 import check, read, signed, replay, require
from check802 import backward, rival
from check689 import changes


def compare(center,prior):
    clean,_ = check(center,prior)
    require(clean==12,'clean twins')
    groups = {}
    for r in read(center)+read(prior):
        d = r['blocks'][7]['snapshot']
        soft = signed(d['soft'],d['truth'])
        values = []
        for j in (6,7,8):
            block = soft[180*j:180*(j+1)]
            cost,i,k,_ = backward(block)
            require(rival(block)==(cost,i,k),'rival')
            values.append((sum(map(abs,block)),cost))
        if r['task'].endswith('pure'):
            continue
        side = 'early' if '812early-' in r['task'] else 'late' if '812late-' in r['task'] else 'center'
        groups[r['seed'],side] = values
        winners = replay(d)
        wrong = changes(d['full'],d['truth'])
        roll = changes(d['emitted'],d['truth'][:776])
        counts = Counter(sum(((p>>i)&1)!=d['truth'][i] for i in range(720))
                         for p in winners[719:])
        print(r['seed'],side,values,'file',r['whole']['overlap_bit_errors'],
              'stream',len(roll),'full',len(wrong),'changed',sorted(roll^wrong),
              'horizons',dict(counts))
    for side,n in (('early',0),('late',2)):
        total = 0
        for seed in sorted({k[0] for k in groups}):
            a,b = groups[seed,'center'][n],groups[seed,side][n]
            total += int(b[0]<a[0] and b[1]<a[1])
            print(side,seed,'neighbor delta',b[0]-a[0],b[1]-a[1])
        print(side,total,'pass' if total>=3 else 'fail')


if __name__=='__main__':
    compare(*sys.argv[1:])
