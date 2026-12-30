# SPDX-License-Identifier: GPL-3.0-or-later
"""Contrast the recurring wrong word with truth while excluding a fold from gain."""
from collections import Counter
from train603c import TRACE, encode, np
from shared604fs import fr, EXPECTED

OBS=TRACE[TRACE.index('            for (int i=0;'):TRACE.rindex('        }')]


def labels(word):
    assert len(word)==10
    return encode(np.unpackbits(np.frombuffer(bytes.fromhex(word),dtype=np.uint8)))


def weights():
    i=np.arange(40)
    delta=i[:,None]-i[None,:]
    w=np.maximum(9-abs(delta),0)*(delta%4!=0)
    return w/w.sum(axis=1,keepdims=True)


def score(word,corr,used):
    z=corr[np.arange(40),:,labels(word)]
    gain=weights()@z
    value=2*(z*gain.conj()).real-abs(gain)**2
    return (used*value).sum(axis=1).reshape(10,4).sum(axis=0)


def measure(seed,ref,trace):
    target=ref[20:30]
    opts=[tuple(s.split()[1:]) for s in trace if s.startswith('Option ')]
    same=Counter(x for _,x,y in opts if x==y)
    assert (*fr.summarize(target,opts),same[target])==EXPECTED[seed]
    return target,same,*observations(trace)


def observations(trace):
    lines=[list(map(float,s.split()[1:])) for s in trace if s.startswith('C603 ')]
    data=np.array(lines)
    assert data.shape==(40,142) and (data[:,1]==15).all()
    np.testing.assert_array_equal(data[:,0],np.arange(40))
    packed=data[:,7:].reshape(40,15,9)
    used=packed[:,:,0]
    assert np.isin(used,(0,1)).all() and used[:,7].all()
    corr=packed[:,:,1::2]+1j*packed[:,:,2::2]
    first,=[s.split()[1] for s in trace if s.startswith('Self ')]
    np.testing.assert_array_equal(labels(first),data[:,2])
    return corr,used


def compare(seed,record,pattern):
    target,same,corr,used=record
    if seed in fr.p.WRONG:
        votes,rival=max((n,x) for x,n in same.items() if x!=target)
        assert votes=={4909562:518,4800329:183}[seed]
        assert sum(n==votes for n in same.values())==1
    else:
        assert len(same)==1
        rival=f'{int(target,16)^pattern:010x}'
    truth=score(target,corr,used)
    margin=truth-score(rival,corr,used)
    other=[score(x,corr,used).sum() for x in same if x!=target]
    print(seed,'distance',fr.t.distance(rival,target),'folds',margin.tolist(),
          'total',float(margin.sum()),'distinct',len(same),
          'ahead',sum(bool(x>truth.sum()+1e-9) for x in other),
          'tied',sum(bool(abs(x-truth.sum())<=1e-9) for x in other),
          'best margin',float(truth.sum()-max(other)) if other else None,flush=True)
    return margin.sum()>0


def report():
    original=fr.audit
    records={}
    def collect(seed,j,ref,row,trace):
        original(seed,j,ref,row,[s for s in trace if not s.startswith('C603 ')])
        assert seed not in records
        records[seed]=measure(seed,ref,trace)
    marker='            /* LAMBDA */'
    assert fr.OPTIONS.count(marker)==1
    with fr.a.patch.object(fr,'audit',collect),fr.a.patch.object(
            fr,'OPTIONS',fr.OPTIONS.replace(marker,OBS+marker)):
        fr.report()
    assert set(records)==set(EXPECTED)
    target,votes,_,_=records[4909562]
    winner,n=votes.most_common(1)[0]
    pattern=int(target,16)^int(winner,16)
    assert n==518 and pattern.bit_count()==3
    results=[compare(seed,r,pattern) for seed,r in records.items()]
    print('positive margins',sum(results),'of',len(results))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
