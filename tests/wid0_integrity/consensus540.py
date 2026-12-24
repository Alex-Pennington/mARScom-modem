# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit the unchanged 539 decision before looking at any reference bits."""
import challenge539 as check
from challenge539 import decision, losses, BANDS, read, estimate, word, unpack
from shadow540 import S, OUT, root, passes, grid, np, patch, sha256

CASES = [(S,3),(5370503,4),(5310204,3),(5370504,9),(5370506,3)]


def receiver(s,i):
    folder,prefix = (OUT,'part-1') if s==S else (root,'stock')
    digest = sha256((root/str(s)/'audio').read_bytes()).hexdigest()
    assert (folder/str(s)/'ready').read_text()==digest
    z = grid(s,i,folder,prefix)
    base = passes(s,i,folder,prefix)
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    return z,base,BANDS[b],d,r.frequency


def score(z,base,band,d,f):
    pools,values = [],[]
    original = check.project532.project
    def trace(*args):
        row = original(*args)
        pools.append(row[0])
        return row
    def inspect(*args):
        v = losses(*args)
        values.append(v)
        return v
    with patch.object(check.project532,'project',trace), patch.object(check,'losses',inspect):
        words,pick,why = decision(z,base,band,d,f)
    assert len(pools)==6 and len(values)==4
    return dict(base=base,words=words,pools=pools,loss=values,pick=-1 if pick is None else pick,why=why)


def reference(s,i):
    return word(unpack((root/str(s)/'reference').read_text())[40*i:40*(i+1)])


def audit(row,truth):
    words,loss = row['words'],row['loss']
    err = lambda w:int(w^truth).bit_count()
    best = loss.sum(2).argmin(1)
    print(str(row['why']),'n',len(words),'passes',list(map(err,row['base'])),
          'coverage',[int(truth in p) for p in row['pools']],
          'nearest',min(map(err,words)),'leaders',list(map(err,words[best])),
          'unique',len(set(best)),'accepted errors',None if row['pick']==-1 else err(row['pick']),flush=True)


if __name__=='__main__':
    for s,i in CASES:
        row = score(*receiver(s,i))
        np.savez(OUT/f'{s}_{i}.npz',**row)
    for s,i in CASES:
        with np.load(OUT/f'{s}_{i}.npz') as row:
            print(s,i,end=' ')
            audit(row,reference(s,i))
