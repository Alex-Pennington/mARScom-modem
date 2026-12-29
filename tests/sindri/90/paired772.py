"""Disjoint C12800US challenge of global and per-block one-bit choices."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from arm770 import PINS
from floor758 import errors
from taps767 import score


def challenge(bundle, confirm):
    files = dict(PINS, **{
        'task.py':'b26738a6eb4221243ec120df104de6264bdc0fcce530ae9b0fba25d6e494c8af',
        'filters.py':'ea894a3486ac164b5447e7176cd2c17840ccdeac957b2950f6ca092aa698137a'})
    for name,pin in files.items():
        assert sha256((bundle/name).read_bytes()).hexdigest()==pin
    # Reuse only the local bundle's transmitter, channel and paired native observer.
    source = (bundle/'task.py').read_text()
    head,sep,_ = source.partition('short=a.truth[:120]')
    assert sep and head.count('a = setup(True)')==1
    a = SimpleNamespace(work_dir=Path.cwd())
    ns = dict(__file__=str(bundle/'task.py'),a=a)
    exec(compile(head.replace('a = setup(True)',''), 'paired observation', 'exec'),ns)
    render = ns['render']
    groups = {}
    for seed in ([7720102] if confirm else range(7720101,7720105)):
        a.seed = seed
        truth = random.Random(seed).randbytes(240)
        a.truth = truth
        source = render(truth)
        for arm in (('aligned','dip') if confirm else ('aligned','advance','echo','dip')):
            pcm = ns['channel'](source,arm if arm!='dip' else 'aligned')
            if arm=='dip':
                for i in range(2400):
                    j = 18316+i
                    pcm[j] = ns['clamp'](pcm[j]*abs(np.cos(np.pi*i/2400)))
            raw,soft,clean,_ = ns['observe'](pcm,1920)
            if confirm:
                row = ns['compare'](pcm,raw,soft,clean,_)
                bit = row['test']
                assert bit>=0
                contrast = sum(u-v for u,v,_,_ in row['segments'])
                print('QR',arm,bit,contrast,bit in row['errors'],row['selected']!=row['whole'])
            m = np.abs(soft)
            scores = {}
            unique = []
            stock = render(raw)
            for lo,hi in ((0,1536),(1536,1920)):
                ids = np.flatnonzero(m[lo:hi]==min(m[lo:hi]))+lo
                unique.append(len(ids)==1)
                if not clean or len(ids)!=1:
                    continue
                j = int(ids[0])
                other = bytearray(raw)
                other[j//8] ^= 1<<(j%8)
                waves = np.array([stock,render(other)],dtype=float)
                scores[j] = score(np.asarray(pcm,dtype=float),waves)
                assert np.isfinite(scores[j])
            positive = {j for j,v in scores.items() if v>0}
            lowest = set(np.flatnonzero(m==m.min()))
            global_flip = positive & lowest if len(lowest)==1 else set()
            block_flip = positive if all(unique) and len(positive)==1 else set()
            old = errors(raw,truth)
            if confirm:
                assert abs(scores[bit]-contrast)<.001
                assert (bit in global_flip)==(row['selected']!=row['whole'])
                print('reference',arm,scores,sorted(global_flip-old))
            prior = old ^ global_flip
            new = old ^ block_flip
            print(seed,arm,int(clean),len(old),len(prior),len(new),
                  len(new-old),len(new-prior),len(positive),int(all(unique)))
            groups.setdefault(arm,Counter()).update(
                n=1,clean=int(clean),stock=int(not old),prior=int(not prior),
                selected=int(not new),gain=int(bool(prior) and not new),
                loss=int(bool(new) and not prior),stock_loss=int(bool(new) and not old),
                added=len(new-old),added_vs_prior=len(new-prior),residual=len(new))
    for arm,c in groups.items():
        print(arm,dict(c))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    bundle = Path(sys.argv[1]).resolve()
    original = Path.cwd()
    with TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            challenge(bundle,sys.argv[2:]==['confirm'])
        finally:
            os.chdir(original)
