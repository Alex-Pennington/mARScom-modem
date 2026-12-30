# SPDX-License-Identifier: GPL-3.0-or-later
"""At fixed exact training, compare selected fingers on the same stored samples."""
from symbols604ge import np,h,f,matched,soft_bits,compare,decode,report


def masks(seed,used):
    assert used.shape==(40,15) and np.all(used[:,7]==1)
    center=np.zeros_like(used)
    center[:,7]=1
    yield 'stock',used
    yield 'center',center
    if seed==4801966:
        assert used.sum()==43
        for offset,n in [(2,1),(7,2)]:
            assert used[:,7+offset].sum()==n
            keep=used.copy()
            keep[:,7+offset]=0
            yield f'omit+{offset}',keep


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    labels=h.labels(target)
    for frame,obs in [('native',corr),('flat',raw)]:
        baseline=decode(target,obs,used)
        expected={4808152:(22 if frame=='native' else 23),4808102:26,4801966:25}
        assert f.fr.t.distance(target,baseline)==expected.get(seed,0)
        if seed==4801966:
            positions=[(int(i),int(j)-7) for i,j in np.argwhere(used) if j!=7]
            assert positions==[(8,2),(11,7),(12,7)]
            assert all(labels[i]==h.labels(baseline)[i] for i,_ in positions)
        for arm,mask in masks(seed,used):
            output=decode(target,obs,mask)
            m=matched(obs,mask,labels)
            a,b=compare(m,soft_bits(m),labels,h.labels(baseline))
            if arm=='stock':
                original=(a,b)
            if seed==4801966:
                assert output==baseline
                np.testing.assert_allclose([a,b],original,atol=1e-9,rtol=0)
            if arm=='center':
                assert (output!=baseline)==(seed in (4808102,4902794,4808288))
            if output==baseline:
                assert b.sum()<=1e-8
            print(seed,frame,arm,int(mask.sum()),int(output==baseline),
                  f.fr.t.distance(baseline,output),f.fr.t.distance(target,output),
                  float(a.sum()),float(b.sum()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
