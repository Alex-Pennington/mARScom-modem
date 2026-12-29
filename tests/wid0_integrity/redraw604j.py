# SPDX-License-Identifier: GPL-3.0-or-later
"""Change only AWGN stream on the selected 604i channels. Never select a delivery."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys

from common604 import change, run
from cycles604i import DEST, MANIFEST, bits, cases, closed, encode, image, inputs, np, rake
from pool_worker import score


def build(dest):
    shutil.copytree('order523',dest,ignore=shutil.ignore_patterns('probe'))
    f = dest/'channel/appe_channel.h'
    f.write_text(change(f.read_text(),'Rng rng(c.seed, 1);','Rng rng(c.seed, 60410);'))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(dest),'-DM110D_WALSH_FING_THR=2.0',
                    dest/'bench.cpp','-o',dest/'probe'],check=True)


def reference(row,traces):
    seed = row[0][0]
    words = json.loads((traces/str(seed)).read_text())
    truth = bits(row[1])
    with np.load(DEST/f'{seed}.npz') as z:
        for i,(data,first,word) in enumerate(zip(z['data'],z['first'],words,strict=True)):
            ref = truth[40*i:40*(i+1)]
            if len(ref)<40 or word[3]<.25:
                continue
            corr,pre,_,state = inputs(data,first,word)
            for _ in range(8):
                nxt = closed(rake(corr,pre,encode(state)))
                if np.array_equal(state,nxt):
                    break
                state = nxt
            else:
                raise ValueError('missing fixed point')
            fixed = ''.join(map(str,state))
            group = 'wrong-fixed' if fixed!=ref else 'converged' if word[1]!=ref else 'exact'
            yield i,group,ref,word[1],fixed


def measure(root,traces):
    counts = Counter()
    with TemporaryDirectory() as folder:
        d = Path(folder)
        build(d/'redraw')
        for order,row in cases(image(root,MANIFEST),3,1,3):
            t = row[0].copy()
            assert t[1]==-3 and t[8]=='dual'
            refs = list(reference(row,traces))
            for snr in (-3,8):
                t[1] = snr
                wave = d/'wave'
                digest,trial,_ = run(t,order,wave,exe=d/'redraw/probe')
                assert (digest,trial)==run(t,order,wave,True)[:2]
                assert row[1]==trial[1]
                a = trial[2][0]
                print(t[0],snr,score(trial),'EOM',a[2:4],'calls',a[5],flush=True)
                endpoint = a[1] and a[2] and a[3]==4*len(row[1]) and len(a[-1])==len(row[1])
                for i,group,ref,old,fixed in refs:
                    out = bits(a[-1])[40*i:40*(i+1)] if endpoint else ''
                    label = ('missing' if not out else 'exact' if out==ref else
                             'fixed' if out==fixed else 'old' if out==old else 'different')
                    counts[snr,group,label]+=1
                    if group!='exact' or out!=ref:
                        print(' ',i,group,label,sum(x!=y for x,y in zip(ref,out)) if out else '-',
                              'same errors',sum(x==y!=z for x,y,z in zip(fixed,out,ref)))
                if score(trial)[0]=='E':
                    break
    assert [sum(v for (s,g,_),v in counts.items() if s==-3 and g==group)
            for group in ('wrong-fixed','converged','exact')]==[4,3,58]
    print(counts)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    measure(*map(Path,sys.argv[1:]))
