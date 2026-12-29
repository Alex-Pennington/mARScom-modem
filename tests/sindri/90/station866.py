"""Apply the live_110a check conversion on the fixed full cuts, offline."""
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

from application865 import run, require


def convert(rate, x):
    require(rate == 48000 and x.dtype == np.dtype('<i2'), 'source')
    y = resample_poly(x.astype(float), 8000, rate)
    return 8000, np.clip(np.round(y), -32768, 32767).astype(np.int16)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]), convert=convert)
