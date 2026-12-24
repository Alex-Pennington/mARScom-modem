# SPDX-License-Identifier: GPL-3.0-or-later
"""Find the first loss of evidence. Synthetic labelled audit only.
Compare identical counterfactual words with normalization held fixed.
"""
import os
import subprocess
from copy import copy
from freeze539 import (freeze, np, ROOT, TARGET, CASES, grid, passes, read,
                       estimate, BANDS, json, sha256)
from delivered538 import prepare, OUT, word, unpack
from lock538 import sample, recover, models, WORK
from refit536 import fit, fixed, held, refits, matrix, translate
from audit525 import fit as segments


def observations(s,i,z,words):
    p = ROOT/str(s)
    t,order,seed,digest,_ = json.loads((p/'receiver').read_text())
    n = (p/'audio').stat().st_size//8
    def payload(w):
        data = np.packbits(np.roll((w>>np.arange(40))&1,6)).tobytes()
        assert word(unpack(data.hex()))==w
        return data
    args = [OUT/'probe',t[0],'short',*t[1:9],i,order,'unused','unused']
    env = dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed))
    result = subprocess.run(list(map(str,args)),env=env,check=True,capture_output=True,
                            input=b''.join(map(payload,words)))
    a = np.frombuffer(result.stdout,'f8')
    assert sha256(a[:n]).hexdigest()==digest
    y = a[3*n:5*n].view('c16')
    x = a[5*n+1:].reshape(len(words)+1,3*n)[:,n:].view('c16')
    np.testing.assert_array_equal(x[0],x[1])
    # Recover the locked coordinates from the same observed receiver grid.
    from scipy.signal import correlate
    v = abs(z.y[1])**2
    template = np.zeros(2*len(v)-1)
    template[::2] = v-v.mean()
    k = correlate(abs(y)**2,template,mode='valid').argmax()
    pos,f = recover(y,z.y[1],k)
    assert abs(read(s).frequency-f)<1e-7
    times = pos+2*np.arange(len(v))
    np.testing.assert_allclose(sample(y,f,times),z.y[1],rtol=0,atol=1e-8)
    def advantage(obs,pred):
        loss = (abs(pred-obs)**2).sum(1)
        # Same normalization for the full and cropped comparison.
        return (loss-loss[0])/np.vdot(z.y[1],z.y[1]).real
    full = advantage(y,x[1:])
    crops = np.stack([sample(row,f,times) for row in x[1:]])
    return full,advantage(z.y[1],crops),crops[0]


def audit(s,i,frozen):
    z = grid(s,i,ROOT,'stock')
    native = passes(s,i,ROOT,'stock')
    r = read(s)
    band,_,delay,_,_ = estimate(r)[-1]
    model = translate(z,BANDS[band],r.frequency,delay)
    if s==TARGET:
        winner = frozen[i]
    elif s==5351501:
        assert not z.lag
        winner = native[2]
    else:
        # Add the previously reported 21-error rival as a diagnostic only.
        # Its gain fit is privileged and it cannot be a receiver candidate source.
        from phase537 import freeze as clock_phase
        from noise537 import DEST
        phase = clock_phase((s,2,(3,4),None))
        m,original,_ = next(models(s,i,z,phase,r.frequency))
        clean = grid(s,i,DEST,'part0').y[1]
        truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
        assert truth not in original
        m.y = np.stack([clean,clean,z.y[1]])
        g = fit(m,truth,4)[:,0:1]
        rival = original[fixed(m,original,np.repeat(g,3,axis=1))[:,2].argmax()]
        assert int(rival^truth).bit_count()==21
        native = (*native,rival)
        winner = truth
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
    assert winner==truth
    words = np.array([truth,*native])
    full,crop,clean = observations(s,i,z,words)
    oracle = copy(model)
    oracle.y = np.tile(clean,(3,1))
    fixed_gain = fit(oracle,truth,4)
    def relative(values):
        return values[0]-values
    v = [full,crop,relative(fixed(model,words,fixed_gain)[:,1]),
         relative(fixed(model,words,held(model,4))[:,1]),
         relative(refits(model,words,4)[:,1])]
    if z.lag:
        v.append(relative(np.array([segments(z,matrix(z,w)).max() for w in words])))
    print(s,i,'lag',z.lag,'spacing',delay,'errors',[int(w^truth).bit_count() for w in native],
          'gaps per thousand by stage',np.round(1000*np.stack(v)[:,1:],3),flush=True)


if __name__=='__main__':
    frozen = freeze()
    prepare()
    for seed,indices in CASES:
        for index in indices:
            audit(seed,index,frozen)
