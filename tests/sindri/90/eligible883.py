"""Distinguish a forced comparison from an eligible one on intact 8820101."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from context879 import flip
from noise774 import local, fade
from taps767 import score


def run(a,ns):
    a.seed = 8820101
    a.truth = Random(a.seed).randbytes(240)
    x = ns['render'](a.truth)
    clear = ns['channel'](x,'aligned')
    raw,soft,clean,variant = ns['observe'](clear,1920)
    assert raw == a.truth and clean
    row = ns['compare'](clear,raw,soft,clean,variant)
    order = sorted(range(len(soft)), key=lambda j:abs(soft[j]))
    assert row['test']==order[0] and abs(soft[order[0]]) < abs(soft[order[1]])
    for bit in (581,order[0]):
        z = ns['render'](flip(raw,bit))
        print('bit',bit,'rank',order.index(bit)+1,'magnitude',abs(soft[bit]))
        for label,p,q in [('flat',x,z),('imposed',fade(x,.5),fade(z,.5))]:
            first,*parts = ns['run']('fit',feed=(clear+p+q).tobytes()).stdout.splitlines()
            qr = sum(float(r.split()[0])-float(r.split()[1]) for r in parts)
            ref = score(np.asarray(clear,dtype=float),np.asarray([p,q],dtype=float))
            assert abs(qr-ref)<.001
            print(label,int(first),round(qr,3),round(ref,3))
    print('frozen changed',row['selected']!=row['whole'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with local(Path(sys.argv[1]).resolve()) as args:
        run(*args)
