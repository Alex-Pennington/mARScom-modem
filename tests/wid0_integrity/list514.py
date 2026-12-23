# SPDX-License-Identifier: GPL-3.0-or-later
"""New closed paths from common-component gain. Keep eight per start
and rescore each complete waveform. Reference only for offline audit."""
from common514 import pair,np,cached,trial
from timing514 import fixture
from cross513 import fit,original,grid,first,apply

def outputs(reg):
    def parity(taps):
        return np.bitwise_xor.reduce([(reg>>k)&1 for k in taps])
    return parity([0,2,3,5,6]),parity([0,1,2,3,6])

def digits(bits):
    reg=sum(np.roll(bits,k,axis=-1)<<k for k in range(7))
    a,b=outputs(reg)
    u=np.empty((len(bits),80),int)
    u[:,np.arange(80)*11%80]=np.stack([a,b],axis=-1).reshape(-1,80)
    return u[:,::2]*2+u[:,1::2]

def paths(q,width=8):
    a,b,c,d=q.T
    ll=np.stack([np.maximum(a,b)-np.maximum(c,d),np.maximum(a,c)-np.maximum(b,d)],axis=1)
    L=ll.ravel()[np.arange(80)*11%80].reshape(40,2)
    state=np.arange(64)
    pred=(state[:,None]>>1)+np.array([0,32])
    o1,o2=outputs(2*pred+(state[:,None]&1))
    cost=np.full((64,64,width),-np.inf)
    cost[state,state,0]=0.
    word=np.zeros_like(cost,dtype=np.int64)
    for j,(l,r) in enumerate(L):
        value=cost[:,pred]+((1-2*o1)*l+(1-2*o2)*r)[:,:,None]
        v=value.reshape(64,64,2*width)
        order=np.argsort(-v,axis=-1,kind='stable')[:,:,:width]
        cost=np.take_along_axis(v,order,axis=2)
        word=np.take_along_axis(word[:,pred].reshape(v.shape),order,axis=2)
        word|=((state&1)<<j)[None,:,None]
    final=cost[state,state].ravel()
    w=word[state,state].ravel()
    assert np.isfinite(final).all() and len(np.unique(w))==len(w)
    bits=(w[:,None]>>np.arange(40))&1
    u=digits(bits)
    signs=1-2*np.stack([u>>1,u&1],axis=2)
    assert np.allclose((signs*ll).sum((1,2)),final,rtol=1e-11,atol=1e-10)
    return bits,u,final

def search(A,y):
    q=(2*(A.conj()@y).real-(abs(A)**2).sum(1)).reshape(40,4)
    bits,d,v=paths(q)
    h=np.zeros((len(d),160))
    h[np.arange(len(d))[:,None],np.arange(40)*4+d]=1
    G=(A.conj()@A.T).real
    s=((2*(A.conj()@y).real-h@G)*h).sum(1)
    return bits,v,s

def reference(seed,z):
    u=np.unpackbits(np.frombuffer(bytes.fromhex(fixture(seed)),dtype=np.uint8)).astype(int)
    truth=np.roll(u[320:360],-6)
    assert np.array_equal(digits(truth[None])[0],z.d[-1])
    return truth

def audit(A,y,truth):
    bits,v,s=search(A,y)
    err=(bits!=truth).sum(1)
    i=np.flatnonzero(err==0)
    return [int(err.min()),int(err[v.argmax()]),int(err[s.argmax()]),
            int((s>s[i.item()]).sum()) if len(i) else None]

if __name__=='__main__':
    W=fit(original(grid(first))[:8])
    for n in pair:
        z=cached(n)
        A,g,ref=trial(z,n)
        truth=reference(z.key[0],z)
        for label,gain in [('common',g),('oracle',ref)]:
            for noise,F in [('raw',lambda a:a),('white',lambda a:apply(a,W))]:
                print(n,label,noise,audit(F(A*gain),F(z.y[1]),truth),flush=True)
