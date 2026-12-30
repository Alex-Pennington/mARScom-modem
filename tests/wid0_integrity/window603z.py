# SPDX-License-Identifier: GPL-3.0-or-later
"""Pair full and half gain-window radius in shadow training at native phase."""
from pathlib import Path
import sys
from rotate603y import check, change, instrument as paired, summarize


def instrument(s):
    s = paired(s)
    start = s.index('auto train603 =')
    end = s.index('return std::make_pair(s1,s2);',start)
    body = change(s[start:end],'bool flat=false','bool narrow=false')
    body = change(body,'const auto& source603=flat?raw603:corr;',
                  'const auto& source603=corr; const int radius603=narrow?4:8;')
    for a,b in [('i - 8','i - radius603'),('i + 8','i + radius603'),
                ('9 - std::abs(j - i)','radius603 + 1 - std::abs(j - i)')]:
        body = change(body,a,b)
    return s[:start]+body+s[end:]


def analyze(seed,log,base,top):
    rows = [line for line in log if line.startswith('Train603 ')]
    assert len(rows)==4
    for tag,line in zip(('proposal-native','proposal-short','known-native','known-short'),rows):
        print(tag,end=' ')
        summarize(seed,[line],base,top)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
