# SPDX-License-Identifier: GPL-3.0-or-later
"""Recover the novel trace and test the refined winner's support within the
existing shortlist size. Shadow decisions, no endpoint or production edits."""
from agree526 import os,run,setup,dest
from audit525 import read,root,audit,passes
from trend526 import np,profile
from state526 import test

def capture():
    seed=5260301
    t,order=setup(4701030)
    path=root/str(seed)
    os.environ.update(PAYLOAD524=str(seed),NOISE526='5260401',OUT525=str(path),SHIFT524='0')
    digest,(_,truth,[stock]),_=run([*t[:-1],'0'],order,path,exe=dest/'probe')
    other,(_,ref,arms),_=run([*t[:-1],'023'],order,path,True,root/'probe')
    assert truth==ref and digest==other and stock==arms[0] and digest.startswith('555fdf887bd69fbe')
    path.unlink()
    z=read(seed,1)
    audit(z)
    test(z)
    w=np.unique(z.ranked[:,0].astype(np.int64))
    s=profile(z,w,z.y[1:2])[0]
    print('rank',1+int((s>s[w==z.truth].item()).sum()) if z.truth in w else None)
    print('winner errors',(int(w[s.argmax()])^z.truth).bit_count(),'stock?',int(w[s.argmax()])==z.stock)
    print('forced rank',1+int((s>profile(z,np.array([z.truth]),z.y[1:2])[0,0]+1e-10).sum()))


def compare(z):
    leaders=passes(z)[1].reshape(64,24)[:,0]
    all_words=np.unique(z.ranked[:,0].astype(np.int64))
    scores=profile(z,all_words,z.y[1:2])[0]
    index=np.searchsorted(all_words,leaders)
    k=index[scores[index].argmax()]
    pos=1+int((scores>scores[k]).sum())
    select=int(all_words[k]) if pos<=8 else z.stock
    print(z.seed,int(z.full[1]),'state winner rank',pos,'errors stock full leader top8',
          [(int(v)^z.truth).bit_count() for v in [z.stock,all_words[scores.argmax()],all_words[k],select]],flush=True)


if __name__=='__main__':
    if not (root/'5260301.1.3').exists():
        capture()
    for p in sorted(root.glob('*.*.3')):
        compare(read(*map(int,p.name.split('.')[:2])))
