# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe an adjacent word after native recovery, without changing ranking."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from rank603e import pack
from residual603i import ROOT, closed, rake, ramp
from state603f import metric_table, score, state_rank
from width603g import build


def observer(s):
    key = '    std::vector<int> result(channels);'
    return ramp.timing.b.once(s,key,r'''
    const uint64_t test603 = std::strtoull(std::getenv("SHADOW603"),nullptr,16);
    int copies603 = 0, nearest603 = 40;
    for (int k=0;k<int(ranked.size());++k) {
        copies603 += ranked[k].second==test603;
        if (k<shortlist)
            nearest603 = std::min(nearest603,__builtin_popcountll(ranked[k].second^test603));
    }
    std::fprintf(stderr,"OBS603 %d %d %.17g %.17g %010llx\n",
                 copies603, nearest603, score(test603), best.first, (unsigned long long)best.second);
    for(int i=0;i<40;++i) std::fprintf(stderr,"SOFT603 %.17g %.17g\n",s1[i],s2[i]);
''' + key)


def proposed(z):
    # The proposal reads only first-pass training and received correlations.
    x = z['corr'][np.arange(40),:,z['train']][:,[6,8]]
    scores = np.zeros(2)
    for i in range(40):
        w = np.maximum(9-abs(np.arange(40)-i),0)
        w[i] = 0
        gain = w@x/w.sum()
        scores += abs(x[i])**2-abs(x[i]-gain)**2
    assert max(scores)>0 and scores[0]!=scores[1]
    pos = 6 if scores[0]>scores[1] else 8
    mask = z['used'].copy()
    mask[:,pos] = True
    return pos-7, pack(closed(rake(z['corr'],mask,z['train'])))


def audit(out,z,seed,arm):
    assert z['calls'][0]==1
    direction,word = proposed(z)
    bits,base,noise,start = ramp.fixture(out,out,seed)
    wave = out/'wave'
    (ramp.fourier(base,ramp.delay(len(base),start,arm))[0]+noise).tofile(wave)
    result = ramp.invoke(out/'shadow',wave,SHADOW603=f'{word:010x}')
    got = ramp.timing.b.parse_result(result.stdout)
    assert got[:5]==[1,1,1,240,7]
    assert np.array_equal(np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]),np.uint8)),z['delivered'])
    log = result.stderr.splitlines()
    rows = [l.split() for l in log if l.startswith('OBS603 ')]
    assert len(rows)==len(z['calls'])
    _,copies,distance,shadow,best,final = rows[0]
    assert int(final,16)==pack(z['delivered'][40:80])
    soft = np.array([l.split()[1:] for l in log if l.startswith('SOFT603 ')],float)[:40]
    assert soft.shape==(40,2)
    table = metric_table(soft)/np.abs(soft).sum()
    target = score(table,(word<<6)|(word>>34))
    lo,hi,_ = state_rank(table,word,target,1e-11)
    assert hi==lo+1
    print(seed,arm,'offset',direction,'errors',(word^pack(bits[40:80])).bit_count(),
          'state rank',hi,'list copies',copies,'nearest top eight',distance,
          'score',shadow,'native',best,flush=True)


def main(out,controls,fresh):
    for seed,arm,path in [(29120114,1,fresh/'29120114-1.npz'),
                          (29120114,-1,fresh/'29120114--1.npz'),
                          (29120107,1,controls/'plus.npz')]:
        with np.load(path) as z:
            audit(out,z,seed,arm)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        out = Path(folder)
        ramp.build(ROOT,out)
        build(out,'shadow',observer)
        main(out,*map(Path,sys.argv[1:]))
