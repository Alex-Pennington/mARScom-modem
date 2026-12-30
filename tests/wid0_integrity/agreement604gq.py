# SPDX-License-Identifier: GPL-3.0-or-later
"""Do shared wrong words survive the same selection that restores coverage?"""
from pathlib import Path
import subprocess
import tempfile
from collections import Counter
import transfer604gp as gp
from transfer604gp import h,np,report
from union604fv import compare


def build(exe):
    here=Path(__file__).resolve().parent
    inc=here.parents[1]/'third_party/m110-modem/src'
    subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-pthread',
                    '-I',inc,here/'closed604gq.cpp','-o',exe],check=True)


def closed(exe,soft):
    a=np.ascontiguousarray(soft,dtype=np.float64)
    if a.shape[-2:]!=(40,2) or not np.isfinite(a).all():
        raise ValueError('invalid word scores')
    result=subprocess.run([exe],input=a.tobytes(),stdout=subprocess.PIPE,check=True)
    words=result.stdout.decode('ascii').splitlines()
    assert len(words)==a.size//80 and all(len(x)==10 for x in words)
    return np.array(words).reshape(a.shape[:-2])


def variants(used):
    ring=np.r_[0:7,8:15]
    base=np.zeros_like(used)
    frozen=gp.additions(base)
    shifted=base[None,:,:].repeat(len(frozen),axis=0)
    shifted[:,:,ring]=np.roll(frozen[:,:,ring],1,axis=2)
    assert not frozen[:,:,7].any() and not shifted[:,:,7].any()
    np.testing.assert_array_equal(shifted.sum(axis=2),frozen.sum(axis=2))
    return np.maximum(used,np.concatenate([base[None],frozen,shifted]))


def replay(record,exe):
    target,options,_,corr,used,raw=record
    h.fr.summarize(target,options)
    masks=variants(used)
    train=np.stack([h.labels(row[0]) for row in options])
    views=[]
    for k,z in enumerate([corr,raw]):
        decoded=[]
        for start in range(0,len(train),128):
            part=train[start:start+128]
            scores=np.stack([gp.metrics(z,t,masks) for t in part])
            words=closed(exe,scores)
            np.testing.assert_array_equal(words[:,0],[row[k+1] for row in options[start:start+128]])
            decoded.append(words)
        all_words=np.vstack(decoded)
        expected=[[0,4,1,5,1,0,0,0,2],[0,4,5,8,1,1,0,3,2]]
        np.testing.assert_array_equal((all_words[:,1:10]==target).sum(axis=0),expected[k])
        views.append(all_words)
        print('matched original and 604gp',k,flush=True)
    result=np.stack(views)
    assert ((result[:,:,1:10]==target).all(axis=0)).sum()==12
    return result


def shared(view):
    native,flat=view
    return Counter(native[native==flat].tolist())


def paired(target,a,b):
    exact_a=(a==target).all(axis=0)
    exact_b=(b==target).all(axis=0)
    return tuple(int(v.sum()) for v in
                 (exact_a&exact_b,exact_a&~exact_b,~exact_a&exact_b,~exact_a&~exact_b))


def analysis(record,words):
    target,options,_,corr,used,raw=record
    masks=variants(used)
    assert words.shape==(2,1536,19)
    assert target not in words[:,:,0]
    for name,indices in [('base',[0]),('frozen',range(1,10)),('shift',range(10,19))]:
        agrees=[]
        unique=set()
        training=set()
        counts=Counter()
        for i in indices:
            view=words[:,:,i]
            c=shared(view)
            assert c
            unique.update(c)
            agrees.append(sum(c.values()))
            hits=(view==target).all(axis=0)
            assert c[target]==hits.sum()
            training.update(np.flatnonzero(hits).tolist())
            ranks=[]
            for arm,mask in enumerate([used,masks[i]]):
                for k,z in enumerate([corr,raw]):
                    scores={w:float(h.score(w,z,mask).sum()) for w in c}
                    front,place,dom=compare(target,c,scores)
                    counts[arm,k,'truth']+=int(target in front)
                    counts[arm,k,'wrong']+=int(bool(front-{target}))
                    counts[arm,k,'sole wrong']+=int(len(front)==1 and target not in front)
                    ranks.append((len(front),place,dom))
            counts['truth']+=c[target]
            print(name,i,'matches',sum(c.values()),'distinct',len(c),'exact',c[target],
                  'best support',max(c.values()),'front/ranks/dominators',ranks)
        print(name,'agreements',sum(agrees),'unique',len(unique),
              'hit training labels',len(training),'totals',dict(counts))
    for name,arm in [('selected',words[:,:,1:10]),('shift',words[:,:,10:])]:
        print(name,'per frame exact',(arm==target).sum(axis=(1,2)).tolist())
    print('both frames exact, selected vs shift',paired(target,words[:,:,1:10],words[:,:,10:]))


def evaluate(seed,record):
    if seed==4801966:
        with tempfile.TemporaryDirectory() as work:
            exe=Path(work)/'closed'
            build(exe)
            analysis(record,replay(record,exe))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
