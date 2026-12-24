# SPDX-License-Identifier: GPL-3.0-or-later
"""Check admission cost of requiring support from both projected families.
Reuse reported exact winners on delivered words. No new receiver decisions.
"""
from challenge539 import paths,project532,patch,shifted
from consensus540 import receiver,reference
from shadow540 import json,root

CASES = [(5350501,[4,5]),(5351501,[7,8]),(5360503,[0,2,4]),(5390501,[0,1]),
         (5390504,[2,3]),(5390505,[4]),(5390506,[4])]


def main():
    for s,indices in CASES:
        stock = json.loads((root/str(s)/'receiver').read_text())[-1][0]
        for i in indices:
            assert stock[2] and (i+1)*40<=stock[3]
            z,base,band,d,f = receiver(s,i)
            assert len(set(base))>1
            if not z.lag:
                print(s,i,'zero lag, excluded')
                continue
            models = [shifted(z,band,f,d,j-1) for j in range(3)]
            with patch.object(project532,'paths',lambda q,n:paths(q,2)):
                lists = [project532.project(m,j)[0] for j,m in enumerate(models)]
                lists.extend(project532.project(z,j)[0] for j in range(3))
            truth = reference(s,i)
            hits = [int(truth in p) for p in lists]
            print(s,i,'stock errors',int(truth^base[2]).bit_count(),hits,
                  'both',bool(any(hits[:3]) and any(hits[3:])),flush=True)


if __name__=='__main__':
    main()
