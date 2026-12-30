# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline attribution only. Change labels inside the shadow training observer."""
from pathlib import Path
import sys
from retrain603w import check, change, instrument as original, analyze


def instrument(s):
    return change(original(s),'label603[j]=(best.second>>j)&1;',
                  'label603[j]=(truth>>j)&1;')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
