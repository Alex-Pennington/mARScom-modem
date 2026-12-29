# SPDX-License-Identifier: GPL-3.0-or-later
"""Test payload identity across the 604l suffix swap, with full marker comparison."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np
from window604l import build, run, cases, image, MANIFEST, MARK, bits, score


def check(root):
    (order,row), = [(o,r) for o,r in cases(image(root,MANIFEST),3,1,3) if r[0][0]==4804433]
    t = row[0].copy()
    t[1] = 8
    truth = bits(row[1])
    n = len(truth)
    assert n==432
    records = []
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'src')
        wave = d/'wave'
        for mask in (3,7):
            digest,trial,log = run(t,order+10*mask,wave,exe=d/'src/probe')
            assert (digest,trial)==run(t,order,wave,True)[:2]
            window, = [s for s in log if s.startswith('Window604 ')]
            assert window=='Window604 54911 60031' and trial[1]==row[1]
            words = [s.split() for s in log if s.startswith('W604 ')]
            a = trial[2][0]
            assert len(words)==a[4]==12 and not a[5]
            def stream(k):
                return ''.join(w[k][-6:]+w[k][:-6] for w in words)
            first,second = stream(4),stream(5)
            assert second.find(MARK)==a[3] and bool(a[2])==(a[3]>=0)
            assert bits(a[-1])[:n]==second[:n]
            def errors(s,w):
                return [i for i,(x,y) in enumerate(zip(s,w,strict=True)) if x!=y]
            print(mask,score(trial),'quality',[(w[2],w[3]) for w in words[9:]])
            for label,s in [('first',first),('refined',second)]:
                bad = errors(s[:n],truth)
                marker = errors(s[n:n+32],MARK)
                print(label,len(bad),'payload',bad,'marker',marker,'found',s.find(MARK))
                assert len(bad)==(0 if label=='first' else 17)
            records.append((np.fromfile(wave,dtype=np.uint64),first,second))
        (x,f,a),(y,g,b) = records
        diff = np.flatnonzero(x!=y)
        print('first changed sample',diff[0],'initial same',f[:n]==g[:n],
              'refined same',a[:n]==b[:n],'distance',len(errors(a[:n],b[:n])))
        assert diff[0]==60031 and np.array_equal(x[:60031],y[:60031])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
