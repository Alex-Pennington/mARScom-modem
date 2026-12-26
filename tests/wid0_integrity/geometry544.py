# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate exact channel, gain approximation and filtered-noise weighting.
All true-channel responses and absolute coordinates are diagnostic only.
Use the 538 loads. Keep all 646 archived competitors including truth.
"""
from copy import copy
from channel538 import bank, build, design, response, covariance, band, factor, solve, real, LOADS
from channel542 import generate, recover, correlate, sample
from decompose543 import load, reference, np, root, json, exact
from smooth543 import statistics
from confirm536 import held
from refit536 import fit


def basis(z,seed):
    spec,_,old,_,_ = json.loads((root/str(z.s)/'receiver').read_text())
    assert spec[6:9] == [450,2550,'dual']
    raw,waves = generate([seed,'impulse'])
    noise = (z.y[1]-z.clean[1])*z.rot.conj()
    pattern = np.zeros(2*len(noise)-1)
    pattern[::2] = abs(noise)**2-np.mean(abs(noise)**2)
    start = correlate(abs(waves[0])**2,pattern,mode='valid').argmax()
    pos,f = recover(waves[0],noise,start)
    kernel,undo,t = response(waves[1],pos,f,len(noise))
    np.testing.assert_allclose(z.scale*sample(waves[0],f,t),noise,atol=1e-8,rtol=0)
    pred = np.convolve(raw[0],kernel)[np.floor(t).astype(int)+33]
    np.testing.assert_allclose(pred,noise*undo/z.scale,atol=1e-8,rtol=0)
    return pos,f,raw[0]*z.scale,undo*z.rot.conj(),band(covariance(kernel),len(noise))


def margins(rows,templates,obs):
    gram = (templates@templates.conj().T).real
    return ((rows@gram)*rows).sum(1)-2*rows@(templates.conj()@obs).real


def audit(seed):
    z = load(seed)
    pos,f,white,undo,cov = basis(z,seed)
    truth = reference(z.s,z.i)
    j = np.flatnonzero(z.words==truth).item()
    nominal = statistics(z,z.words).sum(2)
    rivals = nominal.argmin(1)
    assert j not in rivals
    x,g,_,clean,sd,_ = bank(z.s,z.i,truth,z.words[rivals[0]],pos,f,len(z.y[1]))
    np.testing.assert_allclose(clean*z.rot,z.clean[1],atol=1e-8,rtol=0)
    np.testing.assert_allclose(sd,z.scale,atol=1e-10,rtol=0)
    rows = design(z.words)
    full = margins(rows,x,white[:x.shape[1]])/(2*sd**2)
    _,check = exact(z,seed,[truth,*z.words[rivals]])
    np.testing.assert_allclose(full[rivals],check[1:],atol=1e-8,rtol=0)

    def report(name,v):
        print(name,'rank',1+int((v<-1e-8).sum()),'best rival gap',round(float(np.delete(v,j).min()),4),
              'observed rivals',np.round(v[rivals],3),flush=True)

    report('white nats',full)
    m = copy(z)
    m.y = np.stack((z.clean[1],z.y[1],z.y[1]))
    common = held(m,1)
    labelled = fit(m,truth,1)
    for loading in LOADS:
        ch = factor(cov,loading)
        def transform(a):
            return solve(ch,real(a,undo))
        y = transform(z.y[1:2])[0]
        unit = 1000/np.dot(y,y)
        gap = margins(rows,transform(g*z.rot),transform(z.y[1:2]-z.clean[1:2])[0])
        report(f'{loading} exact',gap*unit)
        for label,gain in [('clean labelled',labelled[:,0]),('noisy labelled',labelled[:,1]),
                           ('clean shared',common[:,0]),('noisy shared',common[:,1])]:
            templates = transform((z.bank*gain).sum(2).reshape(160,-1))
            v = margins(rows,templates,y)
            v = (v-v[j])*unit
            if loading is None and label=='noisy shared':
                np.testing.assert_allclose(v,nominal[0]-nominal[0,j],atol=1e-8,rtol=0)
            report(f'{loading} {label}',v)


if __name__=='__main__':
    build()
    audit(5426024)
