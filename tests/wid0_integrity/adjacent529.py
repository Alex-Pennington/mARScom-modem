# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc audit of the last eight captures and three overridden blocks.
Capture native and expanded candidates without changing the stock delivery."""
from unittest.mock import patch
import bypass529 as bank
from local529 import fresh
from verify529 import test
from map529 import read,root,counts,unpack,marker,np
from map529 import grid,word
from verify529 import metrics
from trace529 import Path,change

dest = Path('adjacent529')


def hook(src,key,value):
    if 'BANK529' in value:
        value = change(value,'if(expand524){','{')
        value = change(value,'+"."+','+(expand524?".wide.":".native.")+')
        value = change(value,'return original;', 'if(expand524)return original;')
    if '!(bq<.32 && alt_wins)' in value:
        value = change(value,'!(bq<.32 && alt_wins)','(bq<.32 && alt_wins)')
    return change(src,key,value)


def inspect(seed,i):
    with patch.object(bank,'dest',dest),patch.object(bank,'change',hook):
        if not (dest/'probe').exists():
            bank.build()
        if not (dest/f'{seed}.ok').exists():
            bank.bank(seed)
    digest,_,traces = read(seed)
    assert (dest/f'{seed}.ok').read_text()==digest
    z = grid(seed,'stock',i)
    a,b,c = traces['stock'][:,40*i:40*i+40]
    for kind in ['native','wide']:
        pairs = np.fromfile(dest/f'{seed}.{kind}.{i}').reshape(-1,2)
        old,best = map(int,pairs[:2,0])
        assert old==word(b)
        if kind=='native':
            assert best==word(c)
        parents = list(map(int,pairs[2:10,0]))
        pool = sorted(set(parents + [best,old,word(a)]))
        values = np.stack([metrics(z,w) for w in pool])
        np.testing.assert_allclose(values[pool.index(best),:3].max(),pairs[1,1],rtol=0,atol=1e-10)
        winners = np.asarray(pool)[values[:,3:].argmax(0)]
        # Only now compare with the reference. The neighborhood check
        # includes every one- and two-bit move from each of the eight parents.
        ref = unpack((root/str(seed)/'reference').read_text())[40*i:40*i+40]
        target = word(ref)
        gap = min((int(target)^w).bit_count() for w in parents)
        listed = target in pairs[2:,0]
        print(seed,i,kind,'listed',listed,'min distance',gap,'searched',listed or gap<=2,
              'best errors',int(target^best).bit_count(),'shortlist prediction errors',
              [int(w^target).bit_count() for w in winners],flush=True)
    print('errors first refined recovered',[int(sum(ref^w)) for w in [a,b,c]])
    for name,x in [('first',a),('refined',b),('ref',ref)]:
        print(name,'minus recovered',np.round(1000*(metrics(z,word(x))-metrics(z,word(c))),3))


if __name__=='__main__':
    for _,_,seed,_ in fresh():
        test(seed)
    for seed in [5290101,5290102,5290103,5290602,5291106,5291602,5291603]:
        digest,rows,traces = read(seed)
        a,b,c = traces['stock']
        ref = unpack((root/str(seed)/'reference').read_text())
        n = len(ref)
        print(seed,'pass delta',counts(a^b),'changed',counts(b^c),'refined errors',
              counts(b[:n]^ref),'marker errors',[int(sum(x[n:n+32]^marker)) for x in (a,b,c)])
        for i,x in enumerate(counts(a^b)):
            if x:
                print('block',i,'delay quality alternate',np.fromfile(
                    root/str(seed)/f'stock.{i}',count=7)[[1,5,6]])
    for case in [(5291602,1),(5291603,7),(5291603,8)]:
        inspect(*case)
