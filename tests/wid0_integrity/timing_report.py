# SPDX-License-Identifier: GPL-3.0-or-later
"""470 exploratory, 471 disjoint archived check. Events on P trajectory only.
Among blocked proposals seek more improved than worsened blocks and net fewer
bit errors, no clean block damaged. No deployment or message-level inference.
"""
import json, sys
from collections import Counter
from timing_probe import selected, five

def report(panel,path):
    rows=list(map(json.loads,open(path)))
    assert Counter(r[0] for r in rows)==Counter({t[0]:m[6] for t,m,_ in selected(panel)})
    assert len({(r[0],r[2]) for r in rows})==len(rows)
    print('total,unscored',len(rows),sum(r[4] is None for r in rows))
    blocked=[r for r in rows if r[4] is not None and r[8]<=0]
    def show(name,group):
        print(name,len(group),len(set(r[0] for r in group)),
              sum(r[4]>r[5] for r in group),sum(r[4]<r[5] for r in group),
              sum(r[4]==r[5] for r in group),sum(r[4]==0<r[5] for r in group),
              sum(r[4]>0==r[5] for r in group),sum(r[4]-r[5] for r in group),
              sum(r[0] in five for r in group))
    print('rule events seeds better worse tied broken fixed bits_saved five')
    show('blocked',blocked)
    show('accepted',[r for r in rows if r[4] is not None and r[8]>0])
    for name,rule in [('bestTiming',lambda r:r[10]>0),
                      ('anyTiming',lambda r:max(r[7:10])>0),
                      ('nearConsensus',lambda r:min(r[11:14])>0),
                      ('wide',lambda r:r[16]>0),
                      ('margin',lambda r:r[6]>=.015)]:
        show(name,[r for r in blocked if rule(r)])
if __name__=='__main__':
    report(int(sys.argv[1]),sys.argv[2])
