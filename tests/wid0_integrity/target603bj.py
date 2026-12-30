# SPDX-License-Identifier: GPL-3.0-or-later
"""Select exact changes by predeclared fraction, then measure actual exposure."""
from fractions import Fraction
from marker603bi import Path,sys,image,MANIFEST,json,score,residual,EXCLUDE,check


def select(files,arch):
    groups = {3:[],4:[]}
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in EXCLUDE or (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1 or t[1]!=-3):
                continue
            label = residual(r)
            if label and label[0] in groups:
                groups[label[0]].append(r)
    def ratio(r):
        a = r[2][0]
        return Fraction(a[6],a[4])
    for m,g in groups.items():
        g.sort(key=lambda r:(-ratio(r),r[0][0]))
        print(arch,m,len(g),[(r[0][0],str(ratio(r)),sum(ratio(x)==ratio(r) for x in g))
                             for r in g[:2]],flush=True)
        yield from g[:2]


def report(root,exe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,arch):
            check(r,order,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
