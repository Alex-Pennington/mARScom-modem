# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic on synthetic filters only. Estimate edges from the lead,
then require agreement across pooled and both non-overlapping subwindows."""
from unittest.mock import patch
from scipy.optimize import least_squares
import rescue528
from rescue528 import np, welch, sys


def fit(x, length):
    f, psd = welch(x,fs=9600,nperseg=256,noverlap=128,detrend=False)
    use = (f>=150)&(f<=3600)
    logp = np.log(psd[use]/psd.max())

    def logshape(hz, lo, hi):
        # Two eighth-order digital Butterworth edges. No true cutoffs supplied.
        logtan = np.log(np.tan(np.pi*np.clip(hz,1,4799)/9600))
        low, high = np.log(np.tan(np.pi*np.array([lo,hi])/9600))
        return -np.logaddexp(0,16*(low-logtan))-np.logaddexp(0,16*(logtan-high))

    def residual(params):
        lo, hi, scale = params
        return scale+logshape(f[use],lo,hi)-logp

    result = least_squares(residual,[400,2500,0],bounds=([180,1800,-10],[950,3300,5]),
                           loss='soft_l1',f_scale=.5)
    assert result.success
    lo, hi = result.x[:2]
    print('edges',round(lo,1),round(hi,1),flush=True)
    return np.exp(logshape(np.fft.rfftfreq(length,1/9600),lo,hi))


def powers(x):
    for a,b in [(256,1536),(256,896),(896,1536)]:
        yield fit(x[a:b],len(x))


if __name__=='__main__':
    if not (rescue528.dest/'probe').exists():
        rescue528.build()
    with patch.object(rescue528,'powers',powers):
        for args in rescue528.cases(sys.argv[1]):
            rescue528.trial(*args)
