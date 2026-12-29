# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-fade +8 dB and noise-free diagnostics at original draw order."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from common604 import DEST, bits, run, score
from disjoint604e import cases, image, MANIFEST
from marker604d import MARK


def check(root):
    n = 0
    for order,row in cases(image(root,MANIFEST),3,1,3):
        t = row[0].copy()
        if t[0] not in (4804433,4800410):
            continue
        want = bits(row[1])
        for snr in (8,'inf'):
            t[1] = snr
            with TemporaryDirectory() as tmp:
                wave = Path(tmp)/'wave'
                digest,trial,log = run(t,order,wave,exe=DEST/'probe')
                assert (digest,trial)==run(t,order,wave,True)[:2]
            assert trial[1]==row[1]
            a = trial[2][0]
            print(t[0],snr,score(trial),'EOM',a[2:4],'calls',a[5])
            n += 1
            if not a[2]:
                continue
            words = [s.split() for s in log if s.startswith('W604 ')]
            def stream(index):
                return ''.join(w[index][-6:]+w[index][:-6] for w in words)
            first,second,actual = stream(4),stream(5),bits(a[-1])
            if not a[5]:
                assert second.find(MARK)==a[3] and second[:a[3]]==actual
            for label,s in [('initial',first),('refined',second),('delivery',actual)]:
                assert len(s)>=len(want)
                bad = [i for i,b in enumerate(want) if s[i]!=b]
                print(label,len(bad),sorted({i//40 for i in bad}),
                      s.find(MARK) if label!='delivery' else a[3],flush=True)
    assert n==4


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
