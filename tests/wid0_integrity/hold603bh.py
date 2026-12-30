# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the training-only comparison on disjoint stock corrections."""
from exposed603bf import Path,sys,image,MANIFEST,json,residual,score,PRIOR,check

SEEN = PRIOR | {4801165,4810230,4801276,4809792,4900787,4909759,4905377,4909378}


def select(files,arch):
    groups = {3:[],4:[]}
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in SEEN or (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1):
                continue
            label = residual(r)
            if label and label[0] in groups:
                groups[label[0]].append(r)
    for m,g in groups.items():
        level = min(r[0][1] for r in g)
        lowest = [r for r in g if r[0][1]==level]
        print(arch,m,len(g),level,len(lowest),flush=True)
        yield lowest[0]
        if len(lowest)>1:
            yield lowest[-1]


def report(root,exe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,arch):
            check(r,order,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
