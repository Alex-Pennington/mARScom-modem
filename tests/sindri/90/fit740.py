"""Fit a local cubic to attenuated PCM without inverse weighting of noise."""
import inspect
from pathlib import Path
import sys

import numpy as np

import cubic739 as prior
from shift656 import replace_once


def design():
    t = np.arange(-8, 9)
    poly = np.vander(t/8, 4, increasing=True)
    attenuated = poly*np.sin(np.pi*np.abs(t)/2400)[:, None]
    left = np.linalg.pinv(attenuated)
    kernel = poly[5:12]@left
    np.testing.assert_allclose(kernel@attenuated, poly[5:12], atol=1e-12, rtol=0)
    assert np.max(np.abs(kernel[:, 8])) < 1e-10
    return kernel, attenuated@left


def fitted(obs, center):
    x = repair(obs, center)
    local = obs[center-8:center+9]
    for i, row in enumerate(weights, center-3):
        x[i] = clamp(math.fsum(w*y for w, y in zip(row, local)))
    return x


def run(repo, job, timing, saved):
    # Reuse the 739 comparison contract, changing only the repair.
    kernel, _ = design()
    prior.driver.HELPER += 'weights='+repr(kernel.tolist())+'\n'+inspect.getsource(fitted)
    for loc in ('after', 'center'):
        prior.COMPARE = replace_once(prior.COMPARE, f'cubic(xobs, {loc})',
                                     f'fitted(xobs, {loc})')
    prior.run(repo, job, timing, saved)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
