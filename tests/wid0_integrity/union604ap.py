# SPDX-License-Identifier: GPL-3.0-or-later
"""Disentangle finger coverage and training on the same recorded symbols."""
from labels604ao import Path,sys,np,RANKS,rescore,count,digits


def records(d):
    for (seed,j),native in RANKS.items():
        for level in (-3,8):
            for i in range(2):
                with np.load(d/f'{seed}-{level}-{j}-{i}.npz',allow_pickle=False) as x:
                    corr,used,labels,bits = (x[k] for k in ('corr','used','labels','bits'))
                    clean = digits(bits[None])[0]
                    scores = rescore(corr,used,labels)
                    np.testing.assert_array_equal(scores,x['scores'])
                    expected = native[i] if level==-3 else 1
                    assert count(bits,scores)==expected
                    yield (seed,level,j,i),corr,used,labels,bits,clean,expected,int(x['rank'])


def union(used):
    return np.broadcast_to(np.any(used,axis=0),used.shape)


def report(d):
    for key,corr,used,labels,bits,clean,base,oracle in records(d):
        mask = union(used)
        assert np.all(mask>=used)
        truth = count(bits,rescore(corr,used,clean))
        assert truth==oracle
        blind = count(bits,rescore(corr,mask,labels))
        trained = count(bits,rescore(corr,mask,clean))
        print(*key,int(used.sum()),int(mask.sum()),base,blind,truth,trained,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
