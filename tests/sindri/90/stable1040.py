"""Separate wrong decisions that never move from those that later change."""
from pathlib import Path
from random import Random
import sys

import numpy as np
from settle1039 import delays, metrics, observe, winners


def classify(h,truth,lag):
    n = len(truth)
    last = delays(h,n,lag)
    out = np.array([(h[i+lag]>>i)&1 for i in range(n)])
    terminal = np.array([(h[-1]>>i)&1 for i in range(n)])
    wrong = out!=truth
    moved = last!=0
    assert not np.any((out!=terminal)&~moved)
    groups = (wrong&~moved,wrong&moved&(out!=terminal),wrong&moved&(out==terminal),
              ~wrong&moved&(out!=terminal),~wrong&moved&(out==terminal))
    counts = tuple(int(x.sum()) for x in groups)
    assert sum(counts[:3])==wrong.sum()
    assert sum(counts[1:])==moved.sum()
    assert counts[0]+counts[2]+counts[3]==(terminal!=truth).sum()
    return out,terminal,counts


def check(cache,folder,other):
    for seed in (9680101,9680102,10030101,10030102):
        pair = seed<10000000
        src,d,suffix = (other,other,'.cache') if pair else (cache,folder,'')
        for kind in (['0'] if pair else ['noise','intact']):
            key = f'{seed}-{kind}'
            buf = (src/(key+suffix)).read_bytes()
            assert buf[:240]==Random(seed).randbytes(240)
            truth = np.unpackbits(np.frombuffer(buf[:240],dtype=np.uint8),bitorder='little')
            saved = np.frombuffer(buf[240:4920],dtype=np.int8).tolist()
            for name,values in zip(('stock','half'),metrics(src,d,key,suffix),strict=True):
                soft = values.tolist()
                h = winners(soft)
                early,end,_ = observe(saved if name=='stock' else soft,1920)
                if name=='stock':
                    assert soft==saved
                for lag in (34,68):
                    out,terminal,counts = classify(h,truth,lag)
                    if lag==34:
                        np.testing.assert_array_equal(out,early)
                    np.testing.assert_array_equal(terminal,end)
                    print(key,name,lag,*counts,'wrong',int(sum(out!=truth)),int(sum(terminal!=truth)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
