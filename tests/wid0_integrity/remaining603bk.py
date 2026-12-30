# SPDX-License-Identifier: GPL-3.0-or-later
"""Finish the disjoint -3 dB stock-change slice with direct entry checks."""
from marker603bi import Path,sys,image,MANIFEST,json,score,residual,EXCLUDE,check

PREVIOUS = {4805280,4802200,4807529,4809147,4905611,4905263}


def select(files,arch):
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in EXCLUDE or t[0] in PREVIOUS or
                    (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1 or t[1]!=-3):
                continue
            label = residual(r)
            if label and label[0] in (3,4):
                yield r


def report(root,exe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        group = list(select(files,arch))
        assert len({r[0][0] for r in group})==len(group)==3
        for r in group:
            check(r,order,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
