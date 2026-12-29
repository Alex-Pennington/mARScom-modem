"""Reciprocal exchanges on the fixed rival and the full 42-bit interval."""
from pathlib import Path
import sys

import numpy as np
from sites1029 import check
from weight1024 import rival


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    cache,folder = map(Path,sys.argv[1:])
    sites = rival(cache)
    full = np.arange(1356,1440)
    assert len(sites)==18 and set(sites)<=set(full)
    check(cache,folder,[('rival',sites),('interval',full)])
