"""Single-coordinate influences in a paired 150S demapper substitution."""
from collections import Counter
import sys

from check815 import check, read, unpack, decode, marker, changes, require


def perturb(path,prior):
    check(path,prior)
    for r in read(path):
        b = r['blocks'][7]
        d = b['paths815']
        ref = b['truth813']
        stream = sum(d['stream_in'],[])
        swap = stream[:1260]+d['alt_in'][0]+stream[1440:]
        delta = sorted(changes(stream,swap))
        left,right = [unpack(b['outputs815'][k]) for k in ('stream','whole')]
        wanted = changes(left,right)
        print(r['seed'],r['task'].split('-')[-1],len(delta),
              'increments',dict(Counter(swap[j]-stream[j] for j in delta)),flush=True)
        matched = []
        for name,start,end,old,new in [('forward',stream,swap,left,right),
                                       ('reverse',swap,stream,right,left)]:
            exact = set()
            patterns = Counter()
            for j in delta:
                u = start.copy()
                u[j] = end[j]
                bits = decode(u)
                moved = marker(bits)!=1920
                changed = changes(bits[:1920],old)
                added = changes(bits[:1920],ref)-changes(old,ref)
                patterns[tuple(sorted(changed)),len(added),moved] += 1
                if wanted and not moved and bits[:1920]==new:
                    exact.add(j-1260)
            require(sum(patterns.values())==len(delta),'inventory')
            matched.append(exact)
            if delta:
                print(name,sorted(exact),dict(patterns),flush=True)
        if wanted:
            print('both directions',sorted(matched[0]&matched[1]))


if __name__=='__main__':
    perturb(*sys.argv[1:])
