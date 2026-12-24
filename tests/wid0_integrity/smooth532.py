# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare guarded whole-block prediction against the local predictor.
Only gains are held out. The selected words still depend on these samples."""
from project532 import project,map529,patch,bank,root,unpack,word,matrix,np,metrics
from lag531 import dest


def smooth(z,w):
    k=np.arange(z.y.shape[1])+z.start
    v=np.polynomial.legendre.legvander((k+.5)/1280-1,2)
    x=(matrix(z,w)[:,:,None]*v[:,None,:]).reshape(len(k),6)
    loss=np.zeros(3)
    seen=np.zeros(len(k),int)
    for i in range(40):
        test=(k>=i*64)&(k<(i+1)*64)
        train=(k<i*64-z.guard)|(k>=(i+1)*64+z.guard)
        gain=np.linalg.lstsq(x[train],z.y[:,train].T,rcond=None)[0]
        loss+=(abs(z.y[:,test].T-x[test]@gain)**2).sum(0)
        seen+=test
    assert (seen==1).all()
    return 1-loss/(abs(z.y)**2).sum(1)


def check(seed,i,d,folder):
    with patch.object(map529,'root',folder):
        z=map529.grid(seed,f'lag{d}',i)
    t=np.fromfile(root/str(seed)/f'stock.{i}',count=127)
    a,b,c=[word(q) for q in t[7:].astype(int).reshape(3,40)]
    base=folder/str(seed)
    wide=np.fromfile(base/f'lag{d}.wide.{i}').reshape(-1,2)
    candidates={a,b,c,*map(int,wide[1:10,0])}
    native=base/f'lag{d}.native.{i}'
    if native.exists():
        candidates.add(int(np.fromfile(native,count=4)[2]))
    projected=[project(z,j)[1:] for j in range(3)]
    candidates.update(w for pair in projected for w in pair)
    words=sorted(candidates)
    values=np.stack([np.r_[metrics(z,w)[3:]+1,smooth(z,w)] for w in words])
    picks=[words[j] for j in values.argmax(0)]
    margin=np.diff(np.sort(values,axis=0)[-2:],axis=0)[0]
    ref=unpack((root/str(seed)/'reference').read_text())
    truth=word(ref[40*i:40*(i+1)])
    print(seed,i,d,'in pool',truth in candidates,'local/smooth errors',
          [(w^truth).bit_count() for w in picks],'margin',np.round(1000*margin,3),
          'best scores',np.round(values.max(0),3),flush=True)
    return picks,margin,projected


if __name__=='__main__':
    for d in [-10,-11]:
        for s,i in [(5320602,5),(5320602,6),(5311203,3),(5311203,4),(5320603,2)]:
            check(s,i,d,bank if s==5320602 else dest)
