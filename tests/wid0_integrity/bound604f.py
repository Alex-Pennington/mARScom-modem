# SPDX-License-Identifier: GPL-3.0-or-later
"""Test feasibility of every common first-vote fraction cutoff, post hoc only."""
from fractions import Fraction
import json
from pathlib import Path
import sys

from disjoint604e import cases, capture, bits, image, MANIFEST, reduced
from marker604d import preserve, MARK
from support604 import extract


def contrast(words,truth):
    stock = ''.join(w[1] for w in words)
    end = stock.find(MARK)
    assert end==len(truth)
    for i,(first,second,samples,q,_) in enumerate(words[:end//40]):
        if not samples or q<.25:
            continue
        same,m,x,y = extract(samples)
        votes = (m*(abs(x)**2-abs(y)**2)).sum(axis=1)
        ratio = Fraction(int(sum(votes>0)),int(sum(~same)))
        replaced = stock[:40*i]+first+stock[40*i+40:]
        proposal = preserve(stock,replaced,end)
        assert proposal==replaced
        errors = [sum(u!=v for u,v in zip(truth,s[:end],strict=True)) for s in (stock,proposal)]
        yield i,ratio,errors


def run(root):
    truth,words = json.loads(Path('common604/4810427').read_text())
    floor, = list(contrast(words,truth))
    print(4810427,floor)
    assert floor==(1,Fraction(13,20),[7,19])
    # The only disputed words above that fraction in the frozen 604e output.
    for order,row in cases(image(root,MANIFEST)):
        t,truth,(base,_) = reduced(row)
        if t[0] not in (4805581,4903992):
            continue
        words = capture(order,row)
        assert ''.join(w[1] for w in words)[:base[3]]==bits(base[-1])
        point, = [x for x in contrast(words,bits(truth)) if x[1]>floor[1]]
        assert point[1]==Fraction(15,22)
        print(t[0],point,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
