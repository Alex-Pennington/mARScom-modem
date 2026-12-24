# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain disputes at fixed pilot observations. No new receiver trials.
Compare against the older proposal and verify C++ native bank scores.
"""
from guarded541 import stock,propose,sha256
from consensus540 import receiver,reference,score,np
from pilot541 import OUT,root,json


def audit(s):
    path = root/str(s)
    _,_,_,digest,[result] = json.loads((path/'receiver').read_text())
    assert digest==sha256((path/'audio').read_bytes()).hexdigest()
    assert digest==json.loads((OUT/str(s)).read_text())[0]
    ref = stock.unpack((path/'reference').read_text())
    if s==5410508:
        assert not result[2]
        return
    print(s,'EOM',result[2],'reference length',len(ref),'committed',result[4])
    for file in sorted(path.glob('stock.*')):
        i = int(file.suffix[1:])
        if (i+1)*40>len(ref):
            continue
        meta,base = stock.block(s,i)
        if len(set(base))==1:
            if base[-1]!=reference(s,i):
                print('agreed error',i,int(base[-1]^reference(s,i)).bit_count())
            continue
        z,words,band,d,f = receiver(s,i)
        assert base==words
        row = score(z,base,band,d,f)
        old,why = stock.propose(z,base)
        truth = reference(s,i)
        err = lambda w:None if w is None or w<0 else int(w^truth).bit_count()
        native = lambda w:float(stock.fit(z,stock.matrix(z,w)).max())
        print('block',i,'quality',round(meta[5],6),'alt',int(meta[6]),'lag',z.lag,d,band,
              'errors',list(map(err,base)),'539',why,err(old),'541 predictors',row['why'],
              err(row['pick']),'listed',len(row['words']),[int(truth in p) for p in row['pools']])
        print('native fit per thousand vs final',round(1000*(native(truth)-native(base[-1])),4))
        if row['pick']>=0:
            k = np.where(row['words']==row['pick'])[0].item()
            v = np.asarray(row['loss'])
            delta = np.delete(v-v[:,k:k+1],k,axis=1)
            print('stable leads',np.round((delta.sum(2)-np.maximum(0,delta.max(2))).min(1),3))
        for name in ('native','wide'):
            p = path/f'bank.{name}.{i}'
            if not p.exists():
                continue
            bank = np.fromfile(p).reshape(-1,2)
            assert int(bank[0,0])==base[1]
            if name=='native':
                assert int(bank[1,0])==base[-1]
            for w,v in bank[:3]:
                assert abs(native(int(w))-v)<1e-10
            parents = bank[2:,0].astype(int)
            print(name,'ranked',len(parents),'winner errors',err(int(bank[1,0])),
                  'top eight errors',list(map(err,parents[:8])),
                  'nearest all',min(map(err,parents)),'truth present',truth in parents)


if __name__=='__main__':
    for seed in range(5410501,5410509):
        audit(seed)
