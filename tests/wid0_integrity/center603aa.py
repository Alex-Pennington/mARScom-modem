# SPDX-License-Identifier: GPL-3.0-or-later
"""At fixed training width test center-only support in the shadow pass."""
from pathlib import Path
import sys
from rotate603y import check, change, instrument as paired, summarize


def instrument(s):
    s = paired(s)
    start = s.index('auto train603 =')
    end = s.index('return std::make_pair(s1,s2);',start)
    body = change(s[start:end],'bool flat=false','bool center603=false')
    body = change(body,'const auto& source603=flat?raw603:corr;',
                  'const auto& source603=corr;')
    body = change(body,'if (!used[i][o]) continue;',
                  'if (center603 ? o!=R : !used[i][o]) continue;')
    return s[:start]+body+s[end:]


def analyze(seed,log,base,top):
    rows = [line for line in log if line.startswith('Train603 ')]
    assert len(rows)==4
    for tag,line in zip(('proposal-native','proposal-center','known-native','known-center'),rows):
        print(tag,end=' ')
        summarize(seed,[line],base,top)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]),instrument,analyze)
