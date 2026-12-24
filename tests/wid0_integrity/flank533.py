# SPDX-License-Identifier: GPL-3.0-or-later
"""Can agreeing neighbors alone supply gains for a completed interior word?
Compare fixed interpolation against per-word refitting. No parser change."""
from audit525 import matrix,digits
from template533 import np,map529,lag531,ROOT,word,unpack,project,shape,patch,read,evaluate,BANDS
from replay533 import block


def external(s,i,d,folder,prefix,band,frequency):
    x,y=[],[]
    for sign in [-1,1]:
        j=i+sign
        passes=block(s,j)[1]
        assert len(set(passes))==1
        with patch.object(map529,'root',folder):
            side=map529.grid(s,prefix,j)
        side=shape(side,band,frequency,d)
        k=np.arange(side.y.shape[1])+side.start+.5
        use=k>1920 if sign<0 else k<640
        t=(sign*2560+k[use])/1280-1
        a=matrix(side,passes[0])[use]
        x.append((a[:,:,None]*np.column_stack((np.ones(len(t)),t))[:,None,:]).reshape(-1,4))
        y.append(side.y[:,use].T)
    coef,_,rank,_=np.linalg.lstsq(np.vstack(x),np.vstack(y),rcond=None)
    assert rank==4
    return coef.reshape(2,2,3)


def score(z,words,coef):
    k=np.arange(z.y.shape[1])+z.start+.5
    g=coef[:,0,:,None]+coef[:,1,:,None]*(k/1280-1)
    encoded=digits((words[:,None]>>np.arange(40))&1)
    rows=np.zeros((len(words),160))
    rows[np.arange(len(words))[:,None],4*np.arange(40)+encoded]=1
    values=[]
    for j,y in enumerate(z.y):
        a=(z.bank*g[:,j]).sum(2).reshape(160,-1)
        b=2*(a.conj()@y).real
        v=((b-rows@(a.conj()@a.T).real)*rows).sum(1)
        energy=np.vdot(y,y).real
        m=v.argmax()
        residual=y-(matrix(z,words[m])*g[:,j].T).sum(1)
        np.testing.assert_allclose(v[m],energy-np.vdot(residual,residual).real,rtol=0,atol=1e-9)
        values.append(v/energy)
    return np.stack(values).T


def choose(s,i):
    rec=read(s)
    fit=evaluate(rec)['blind']
    d=fit['accepted']
    if not d or any(len(set(block(s,k)[1]))>1 for k in [i-1,i+1]):
        return None
    bands={r[1] for r in fit['choices']}
    if len(bands)!=1 or 0 in bands:
        return None
    band=BANDS[bands.pop()]
    folder,prefix=(ROOT,'stock') if rec.delay else (lag531.dest,f'lag{d}')
    with patch.object(map529,'root',folder):
        z=map529.grid(s,prefix,i)
    plain=shape(z,None,0,d)
    matched=shape(z,band,rec.frequency,d)
    pool=[project(grid,j) for grid in [plain,matched] for j in range(3)]
    words=np.unique(np.concatenate([r[0] for r in pool]+[np.array(block(s,i)[1])]))
    coef=external(s,i,d,folder,prefix,band,rec.frequency)
    v=score(matched,words,coef)
    picks=words[v.argmax(0)]
    return d,words,v,picks


def check(s,i):
    result=choose(s,i)
    if result is None:
        print(s,'lag or flank veto')
        return
    d,words,v,picks=result
    ref=unpack((ROOT/str(s)/'reference').read_text())
    truth=word(ref[40*i:40*(i+1)])
    ix=np.flatnonzero(words==truth)
    print(s,d,len(words),'errors',[int(w^truth).bit_count() for w in picks],
          'best',np.round(1000*v.max(0),3),'rank',1+(v>v[ix.item()]+1e-10).sum(0) if len(ix) else None,
          'margin',np.round(1000*(v[ix.item()]-v[words!=truth].max(0)),3) if len(ix) else None,flush=True)


if __name__=='__main__':
    for seed,index in [(5330301,3),(5320603,2),(4806902,2),(5311203,3),(5270602,1)]:
        check(seed,index)
