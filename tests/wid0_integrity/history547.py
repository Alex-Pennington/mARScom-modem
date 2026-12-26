# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate a common carrier on two complete preceding agreed words only.
Evaluate the receiver fit and the simulated carrier separately at fixed lag.
"""
from dataclasses import replace
from kernel547 import (clips, previous, predict, residuals, summarize, np,
                       times, shifted, passband533, trace, matrix, stock, root,
                       passes, design, sections)


def estimate(p, z, freq):
    f = passband533.read(p.seed).frequency
    if p.block < 2:
        return None
    tau = trace(p.seed, None)
    _, penalty = previous(p, z, freq)
    scans = np.arange(-24,25)/8
    history = []
    for b in (p.block-2,p.block-1):
        old = stock.grid(p.seed,b,root,'stock')
        candidates = passes(p.seed,b,root,'stock')
        if len(set(candidates)) != 1:
            return None
        model = shifted(old,(450,2550),f,z.lag,tau[b]-tau[p.block])
        # Shift the two-word basis to center it on this pair.
        t = times(old) + 2*(b-p.block+1)
        x = design(matrix(model,candidates[0]),t)
        # Whiten at fixed preamble frequency before evaluating CFO.
        data = sections(old,np.column_stack([x,old.y[1]]),f)
        rotation = np.exp(2j*np.pi*t[:,None]*scans*1280/4800)
        history.append(np.column_stack([data[:,:-1],data[:,[-1]]*rotation.conj()]))
    data = np.vstack(history)
    x, y = data[:,:-len(scans)], data[:,-len(scans):]
    # Log determinant is fixed because unitary rotations leave X*X fixed.
    a = x.conj().T @ x + penalty*np.eye(x.shape[1])
    rhs = x.conj().T @ y
    improvement = (rhs.conj()*np.linalg.solve(a,rhs)).sum(0).real
    k = improvement.argmax()
    if k in (0,len(scans)-1):
        return None
    return f+scans[k]


def rotate(z, y, old, new):
    return y*np.exp(-2j*np.pi*(new-old)*times(z)*1280/4800)


def run():
    for clip in clips():
        choice = estimate(clip.p,clip.z,clip.freq)
        assert choice is not None
        for source, f in [('two words',choice),('simulated',75.)]:
            rot = rotate(clip.z,1.,clip.freq,f)
            test = replace(clip, freq=f, y=clip.y*rot, mean=clip.mean*rot,
                           clean=clip.clean*rot, delta=clip.delta*rot)
            prior = previous(clip.p,clip.z,f)
            for carry in (False,True):
                q,g = predict(test.z,test.y,f,prior,carry)
                print(source, round(f,4),carry,residuals(test,g),summarize(test,q),flush=True)


if __name__ == '__main__':
    run()
