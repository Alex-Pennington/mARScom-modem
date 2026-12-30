# SPDX-License-Identifier: GPL-3.0-or-later
"""Account for preserving stock bytes on incomplete locked-L pairs only."""
from collections import Counter
from pathlib import Path
import sys
from fragment603ah import compare,image,MANIFEST,score,fixture,json


def check(root):
    files = image(root,MANIFEST)
    for arch,start,n in [('arm64',4800000,10368),('x86_64',4900016,10352)]:
        seen = set()
        groups = {'full':Counter(),'short':Counter()}
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,truth,(a,p) = row
                if t[0]<start:
                    continue
                assert t[0] not in seen
                seen.add(t[0])
                locked = p if a[2:4]==p[2:4] else a
                trial = a if not locked[2] else locked
                assert locked[2:4]==trial[2:4] and score([t,truth,[a,trial]])[-1]==score(row)[-1]
                if trial[-1]==locked[-1]:
                    continue
                assert not a[2] and not p[2] and trial==a
                assert len(a[-1])==len(p[-1]) and truth==fixture(t[0])
                delta = compare(truth,p[-1],a[-1])
                c = groups['full' if len(a[-1])>=len(truth) else 'short']
                c.update(delta)
                c['pairs']+=1
                c['protected']+=int(delta['old']>0 and delta['new']==0)
                c['lost']+=int(delta['old']==0 and delta['new']>0)
                c['tail_changed']+=int(a[-1][len(truth):]!=p[-1][len(truth):])
                c['tail_only']+=int(delta['fixed']==delta['added']==0)
                c['better']+=int(delta['new']<delta['old'])
                c['worse']+=int(delta['new']>delta['old'])
        assert seen==set(range(start,start+n))
        for kind,c in groups.items():
            print(arch,kind,dict(c))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
