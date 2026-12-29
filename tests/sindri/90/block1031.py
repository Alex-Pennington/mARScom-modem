"""Frozen reciprocal exchanges at the early and full block 7 spans."""
from pathlib import Path
import sys

import numpy as np
from sites1029 import check


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    cache,folder = map(Path,sys.argv[1:])
    check(cache,folder,[('early',np.arange(1260,1356)),('block',np.arange(1260,1440))])
