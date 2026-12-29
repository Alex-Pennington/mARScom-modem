# SPDX-License-Identifier: GPL-3.0-or-later
"""Swap just the last two regions while holding the damaged prefix fixed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from window604l import NOISE, bits, build, cases, change, image, MANIFEST, MARK, run, score

# Frozen error locations from 604m. Scoring only, never input to the receiver.
EXPECTED = [360,361,362,365,370,373,374,376,377,380,381,382,385,390,391,396,397]


def check(root):
    (order,row), = [(o,r) for o,r in cases(image(root,MANIFEST),3,1,3) if r[0][0]==4804433]
    t = row[0].copy()
    t[1] = 8
    truth = bits(row[1])
    assert len(truth)==432
    noise = change(NOISE,'i<end ? 2 : 4;', 'i<end ? 2 : i<end+5120 ? 4 : 8;')
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'src',noise)
        for mask in (11,7):
            wave = d/'wave'
            digest,trial,log = run(t,order+10*mask,wave,exe=d/'src/probe')
            assert (digest,trial)==run(t,order,wave,True)[:2]
            assert 'Window604 54911 60031' in log and trial[1]==row[1]
            words = [s.split() for s in log if s.startswith('W604 ')]
            a = trial[2][0]
            assert len(words)==a[4]==12 and not a[5]
            def stream(k):
                return ''.join(w[k][-6:]+w[k][:-6] for w in words)
            first,second = stream(4),stream(5)
            assert second.find(MARK)==a[3] and bool(a[2])==(a[3]>=0)
            assert bits(a[-1])[:432]==second[:432]
            def errors(s,w):
                return [i for i,(x,y) in enumerate(zip(s,w,strict=True)) if x!=y]
            print(mask,score(trial),a[2:6])
            for label,s in [('initial',first),('refined',second)]:
                bad = errors(s[:432],truth)
                marker = errors(s[432:464],MARK)
                print(label,len(bad),'same wrong',bad==EXPECTED,'marker',marker,'found',s.find(MARK))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
