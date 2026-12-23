# SPDX-License-Identifier: GPL-3.0-or-later
"""Profile timing over a fixed ±0.5 sample around the blind estimate
in eighth-sample steps. Freeze shortlist and gain penalty at center.
Compare raw and original whitening, without labels during selection."""
from cross513 import np, cases, advances, grid, templates, apply, original, fit, first
from spectrum513 import rank, modes, words
from response512 import shaped

def profile(z,k,transform):
    base,_,penalty = rank(z,templates(z,k),transform)
    top = np.argsort(-base)[:16]
    h = words(z)[:-1][top]
    y = transform(z.y[1])
    offsets = np.arange(-4,5)/8.
    freq = np.fft.fftfreq(4096,1/4800.)
    spectrum = np.fft.fft(h@shaped(z),4096)
    phi = modes(z)
    def evaluate(d):
        wave = np.fft.ifft(spectrum*np.exp(2j*np.pi*freq*(k+d)/9600))[:,:z.count]
        X = transform(wave[:,None,:]*phi).transpose(0,2,1)
        adj = X.conj().transpose(0,2,1)
        b = adj@y
        gains = np.linalg.solve(adj@X+penalty*np.eye(3),b[:,:,None])[:,:,0]
        return (b.conj()*gains).sum(1).real/np.vdot(y,y).real
    scores = np.stack([evaluate(d) for d in offsets])
    assert np.max(abs(scores[4]-base[top]))<1e-10
    i,j = np.unravel_index(scores.argmax(),scores.shape)
    return top,scores,offsets,i,j

def report(z,k,transform):
    top,s,d,i,j = profile(z,k,transform)
    errors = z.errors[top]
    return [int(errors[0]),float(k+d[i]),int(errors[j]),
            [int(errors[r]) for r in s.argmax(1)],
            round(float(s[:,errors>0].max()-s[:,errors==0].max()),8) if (errors==0).any() else None]

if __name__=='__main__':
    W = fit(original(grid(first))[:8])
    for t,k in zip(cases,advances):
        z = grid(t)
        print(t,report(z,k,lambda a:a),report(z,k,lambda a:apply(a,W)),flush=True)
