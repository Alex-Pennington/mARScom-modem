# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross the two null fits without changing timing, lists or endpoints.
Rebuild the leading pair's score directly and freeze both noisy fits
before removing evaluation noise. Positive gaps favor the wrong word.
"""
from capture513 import grid, first, second, third, weak, nulls, np
from white512 import apply, fit, corr, words, nulls as original
from model512 import estimated, modes
from response512 import shaped

cases = [first, second, third, *weak]
advances = [1., 1.5, .5, 1., .5]

def templates(z, advance):
    freq = np.fft.fftfreq(4096, 1/4800.)
    spectrum = np.fft.fft(shaped(z), 4096)
    return np.fft.ifft(spectrum*np.exp(2j*np.pi*freq*advance/9600))[:, :z.count]

def compare(z, A, W):
    scores = estimated(z,W,A)
    exact = z.errors[:-1]==0
    truth = np.flatnonzero(exact).item()
    rival = np.argmax(np.where(exact,-np.inf,scores))
    h = words(z)[:-1]
    B = [apply(A*g,W) for g in modes(z)]
    penalty = 2*sum(((h@(U.conj()@U.T).real)*h).sum(1).mean() for U in B)/z.count
    y,clean = apply(z.y[[1,3]],W)
    def costs(i):
        X = np.stack([h[i]@U for U in B],axis=1)
        g = np.linalg.solve(X.conj().T@X + penalty*np.eye(3), X.conj().T@y)
        residuals = np.stack([y,clean]) - X@g
        return ((abs(residuals)**2).sum(axis=1)+penalty*np.vdot(g,g).real)/np.vdot(y,y).real
    gap,clean_gap = costs(truth)-costs(rival)
    assert abs(gap-(scores[rival]-scores[truth]))<1e-10
    return [int((scores>scores[truth]).sum()),int(z.errors[rival]),round(float(gap),8),round(float(clean_gap),8)]

def rms(x):
    return round(float(np.sqrt(np.mean(abs(corr(x)[1:])**2))),7)

def banks():
    a,b = nulls(grid(first)),nulls(grid(second))
    return [np.eye(2),fit(original(grid(first))[:8]),fit(a[:8]),fit(b[:8])]

if __name__=='__main__':
    F = banks()
    for case,advance in zip(cases,advances):
        z = grid(case)
        if case in (first,second):
            x = nulls(z)[8:]
            print(case,'held-out RMS',[rms(apply(x,W)) for W in F],flush=True)
        A = templates(z,advance)
        print(case,'rank minus one, rival errors, noisy/clean gaps',
              [compare(z,A,W) for W in F],flush=True)
