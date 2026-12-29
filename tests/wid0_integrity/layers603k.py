# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate the 29120211 overwrite in the original top-eight expansion."""
from pathlib import Path
from tempfile import TemporaryDirectory

from rank603e import instrument, ramp, run
from width603g import ROOT


def inspect(out):
    run(out,29120211,1)
    run(out,29120211,-1)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        out = Path(folder)
        ramp.build(ROOT,out)
        instrument(out)
        inspect(out)
