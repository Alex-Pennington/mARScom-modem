# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-lock counterfactuals. Use simulated offsets only as diagnostics.
No new payloads. Keep every prediction on the original observed grid.
"""
from dataclasses import replace
from projection547 import (clips, components, observed_fit, project, residuals,
                           summarize, times, np, bits, margins, whitening)
from previous544 import shifted, passband533


def evidence(clip, gain, weighted):
    # Remove the per-fold variance divisor to test score scaling separately.
    z = clip.z
    mean, delta = components(z)
    y = clip.y - (mean*gain).sum(1)
    k = (z.start+np.arange(len(y)))//64
    q = np.empty((40, 4))
    for j in range(40):
        idx = np.flatnonzero(k == j)
        error = y[idx] - (delta[j][:, idx]*gain[idx]).sum(2)
        if weighted:
            error = (whitening(len(idx), clip.freq, .001) @ error.T).T
        q[j] = -(abs(error)**2).sum(1)
    return q


def geometry(clip):
    # 1 ms at 9600 Hz rounds to 10. Both captures use a negative lag.
    # Hold the original pulse shape and sample clock across the four cells.
    f = passband533.read(clip.p.seed).frequency
    for lag in (clip.z.lag, -10.):
        model = shifted(clip.p.z, (450,2550), f, lag, 0)
        for carrier in (clip.freq, 75.):
            rotation = np.exp(-2j*np.pi*(carrier-clip.freq)*times(model)*1280/4800)
            case = replace(clip, z=model, freq=carrier, y=clip.y*rotation,
                           clean=clip.clean*rotation, mean=clip.mean*rotation,
                           delta=clip.delta*rotation)
            g = project(case, 1)
            print('lag, carrier, template residuals', lag, round(carrier,4), residuals(case,g))
            for weighted in (False, True):
                q, _ = observed_fit(case, 1, weighted, case.y, g)
                raw, _ = observed_fit(case, 1, weighted, case.y)
                print('weighted', int(weighted), 'projection, noisy',
                      summarize(case,q)[:3], summarize(case,raw)[:3], flush=True)


def training(clip):
    # Each held-out interval has its own clean/noisy coefficient difference.
    # Separate its intercept and slope, then the two propagation paths.
    t = times(clip.z)
    frame = (clip.z.start+np.arange(len(t)))//64
    for weighted in (False, True):
        q, clean = observed_fit(clip, 1, weighted, clip.clean)
        original, noisy = observed_fit(clip, 1, weighted, clip.y)
        perturbation = noisy-clean
        intercept = np.zeros_like(perturbation)
        for j in range(40):
            mask = frame == j
            basis = np.stack([np.ones(mask.sum()), t[mask]], axis=1)
            coef = np.linalg.lstsq(basis, perturbation[mask], rcond=None)[0]
            np.testing.assert_allclose(basis @ coef, perturbation[mask], atol=1e-10)
            intercept[mask] = coef[0]
        slope = perturbation-intercept
        for name, v in [('none', 0), ('intercept', intercept), ('slope', slope),
                        ('tap zero', perturbation*[1,0]), ('tap one', perturbation*[0,1]),
                        ('both', perturbation)]:
            # All arms use an identical non-oracle variance from the noisy fit.
            gain = clean+v
            test = evidence(clip, gain, weighted)
            baseline = evidence(clip, noisy, weighted)
            scale = (original*baseline).sum(1)/(baseline**2).sum(1)
            np.testing.assert_allclose(baseline*scale[:,None], original, atol=1e-8, rtol=0)
            scaled = test*scale[:,None]
            if name == 'none':
                np.testing.assert_allclose(scaled, q, atol=1e-8, rtol=0)
            print(int(weighted), name, summarize(clip,scaled)[:5],
                  'unscaled rank/errors/omissions',summarize(clip,test)[:3], flush=True)


if __name__ == '__main__':
    for clip in clips():
        geometry(clip)
        training(clip)
