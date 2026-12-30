# SPDX-License-Identifier: GPL-3.0-or-later
"""Localize the effect of adding selected delayed observations. Exact training only."""
from symbols604ge import matched,soft_bits,compare,decode,np,h,f,report,closed

FOCUS=(17,33)
REVERSE=(22,33,35)
OFFSETS=(2,3,4)


def arms(seed,used):
    if used.shape!=(40,15) or not np.all(used[:,7]==1):
        raise ValueError('expected all center observations')
    yield 'base',used
    for offsets in [(j,) for j in OFFSETS]+[OFFSETS]:
        mask=used.copy()
        mask[np.ix_(FOCUS,7+np.array(offsets))]=1
        yield ''.join(map(str,offsets)),mask
    if seed==4808288:
        mask=used.copy()
        mask[list(REVERSE)]=0
        mask[list(REVERSE),7]=1
        yield 'reverse',mask


def ranks(metric,labels,positions):
    return tuple(1+int(np.sum(metric[i]>metric[i,labels[i]])) for i in positions)


def word(metric):
    return np.packbits(closed(soft_bits(metric).ravel())).tobytes().hex()


def evaluate(seed,record):
    target,_,_,corr,used,raw=record
    labels=h.labels(target)
    outputs={}
    for name,z in [('native',corr),('flat',raw)]:
        baseline=decode(target,z,used)
        assert f.fr.t.distance(target,baseline)=={
            4808152:22 if name=='native' else 23,4801966:25,4808102:26}.get(seed,0)
        orig=matched(z,used,labels)
        outputs[name]={}
        for arm,mask in arms(seed,used):
            positions=REVERSE if arm=='reverse' else FOCUS
            metric=matched(z,mask,labels)
            fixed=np.all(mask==used,axis=1)
            np.testing.assert_array_equal(metric[fixed],orig[fixed])
            output=word(metric)
            assert output==decode(target,z,mask)
            outputs[name][arm]=output
            delta=compare(metric,soft_bits(metric),labels,h.labels(baseline))
            print(seed,name,arm,int(np.count_nonzero(used!=mask)),
                  f.fr.t.distance(baseline,output),f.fr.t.distance(target,output),
                  ranks(metric,labels,positions),*(round(float(t.sum()),6) for t in delta))
    print(seed,'same outputs',[arm for arm,w in outputs['native'].items()
                               if w==outputs['flat'][arm]])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
