# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional fixed-pair decomposition. Freeze words, lock and channel.
Split the observed lead into clean signal, interaction, and noise-only fit.
Use new innovations to test the dependence on the one selected draw.
"""
from compact539 import (np, grid, ROOT, patch, project532, paths, block, fit,
                        matrix, unpack)
from map529 import word
from evidence539 import observations
from lock538 import build, generate, recover, sample
from scipy.signal import correlate


def components(z,pair,clean,noise,width):
    # Each segment has a separate two-path complex least-squares fit.
    a,b = [matrix(z,w).reshape(-1,width,2) for w in pair]
    def project(x):
        q,r = np.linalg.qr(x,mode='reduced')
        assert np.min(abs(np.diagonal(r,axis1=1,axis2=2)))>1e-8
        return (q.conj().transpose(0,2,1)@inputs).reshape(-1,len(noise)+1)
    inputs = np.vstack([clean,noise]).T.reshape(-1,width,len(noise)+1)
    def terms(p):
        return np.stack([np.full(len(noise),np.linalg.norm(p[:,0])**2),
                         2*(p[:,0].conj()@p[:,1:]).real,
                         np.sum(abs(p[:,1:])**2,axis=0)])
    return terms(project(a))-terms(project(b))


def audit(s,i,first):
    z = grid(s,i,ROOT,'stock')
    base = block(s,i)[1]
    with patch.object(project532,'paths',lambda q,n:paths(q,2)):
        rival = project532.project(z,1)[2]
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
    assert rival!=base[-1] and truth in (rival,base[-1])
    pair = [truth,base[-1] if truth==rival else rival]
    _,_,clean = observations(s,i,z,pair)
    noise = z.y[1]-clean
    import json
    seed = json.loads((ROOT/str(s)/'receiver').read_text())[2]
    unit = generate([seed,*range(first,first+16)])[1]
    u = np.zeros(2*len(noise)-1)
    u[::2] = abs(noise)**2-np.mean(abs(noise)**2)
    k = correlate(abs(unit[0])**2,u,mode='valid').argmax()
    pos,f = recover(unit[0],noise,k)
    at = pos+2*np.arange(len(noise))
    draws = np.stack([sample(v,f,at) for v in unit])
    draws *= np.vdot(draws[0],noise).real/np.vdot(draws[0],draws[0]).real
    np.testing.assert_allclose(draws[0],noise,atol=1e-8,rtol=0)
    draws[0] = noise
    energy = np.linalg.norm(z.y[1])**2
    print('case',s,i,first,flush=True)
    for width in (96,192,624,1248,2496):
        terms = 1000*components(z,pair,clean,draws,width)/energy
        z.step = width
        scores = [fit(z,matrix(z,w))[1] for w in pair]
        np.testing.assert_allclose(terms[:,0].sum(),1000*(scores[0]-scores[1]),atol=1e-9,rtol=0)
        gaps = terms[:,1:].sum(0)
        print(width,'signal cross noise',np.round(terms[:,0],3),'fresh wins',int((gaps>0).sum()),
              'median',round(float(np.median(gaps)),3),flush=True)


if __name__=='__main__':
    build()
    for j,(s,i) in enumerate([(5390504,2),(5350501,4),(5350501,5),(5390505,4),(5390506,4)]):
        audit(s,i,5391001+20*j)
