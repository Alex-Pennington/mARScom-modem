# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the 1045 contrast on pooled terminal lists."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from halves1045 import run
from three967 import three


def expand(seed,i,v):
    words,tie = three(v[:3840])
    print('boundary',seed,i,tie,flush=True)
    return words


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        run(Path(sys.argv[1]).resolve(),Path(d),*map(Path,sys.argv[2:]),expand=expand)
