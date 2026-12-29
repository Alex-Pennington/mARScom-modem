# SPDX-License-Identifier: GPL-3.0-or-later
"""Stock-endpoint feasibility on 604's 12 zero-recovery traces. No decoder."""
import json
from pathlib import Path

import numpy as np

from support604 import extract

MARK = format(0x4B65A5B2,'032b')


def preserve(stock,trial,end):
    if end<0:
        return stock
    assert stock.find(MARK)==end and len(stock)==len(trial)
    assert stock[40*(end//40):]==trial[40*(end//40):]
    return trial if trial.find(MARK)==end else stock


def shadow(words):
    stock = ''.join(w[1] for w in words)
    end = stock.find(MARK)
    trial = []
    for i,(first,second,samples,q,_) in enumerate(words):
        use = False
        if 40*(i+1)<=end and q>=.25 and first!=second:
            same,m,a,b = extract(samples)
            votes = (m*(abs(a)**2-abs(b)**2)).sum(axis=1)
            use = np.all(votes[~same]>0)
        trial.append(first if use else second)
    return stock,preserve(stock,''.join(trial),end),end


def test(folder):
    zero = '0'*40
    assert preserve(zero,MARK+'0'*8,-1)==zero
    assert preserve(zero+MARK,MARK+'0'*8+MARK,40)==zero+MARK
    # An earlier marker can also cross a complete-word boundary.
    mixed = '0'*32+MARK+'0'*16+MARK
    assert preserve(zero+mixed[40:],mixed,80)==zero+mixed[40:]
    seeds = {4800231,4800394,4800423,4800703,4810427,4810483,4810561,
             4901554,4901694,4901713,4903017,4910396}
    for seed in sorted(seeds):
        truth,words = json.loads((folder/str(seed)).read_text())
        stock,trial,end = shadow(words)
        assert len(truth)==end==trial.find(MARK)
        changes = [i for i in range(len(words)) if stock[40*i:40*i+40]!=trial[40*i:40*i+40]]
        errors = [sum(u!=v for u,v in zip(truth,z[:end],strict=True)) for z in (stock,trial)]
        print(seed,end,changes,errors)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test(Path('common604'))
