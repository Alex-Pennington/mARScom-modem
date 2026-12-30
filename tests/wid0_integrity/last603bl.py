# SPDX-License-Identifier: GPL-3.0-or-later
"""Finish archive coverage for disjoint exact changes at -1 dB."""
from collections import Counter
from marker603bi import Path,sys,image,MANIFEST,json,score,residual,EXCLUDE,check


def select(files,arch):
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in EXCLUDE or (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1 or t[1]!=-1):
                continue
            label = residual(r)
            if label and label[0] in (3,4):
                yield r


def report(root,exe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = list(select(files,arch))
        assert len({r[0][0] for r in rows})==len(rows)
        assert Counter(residual(r)[0] for r in rows)==({3:6,4:4} if order==1 else {3:5,4:1})
        for r in rows:
            check(r,order,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
