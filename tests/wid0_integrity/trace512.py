# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc coverage and ranking audit of the two disjoint wrongs.
Run after auditshift510 and null512. Keep caches outside Git."""
from auditshift510 import Path,inspect,Grid,np,os
from lag512 import infer,filters

def check(t,W):
    row=inspect(t)
    z=Grid(t,t[-1])
    k,s,_,_=infer(z,W)
    print(t,'error blocks',row[1],'N',z.N,'nearest',int(z.errors[:-1].min()),
          'stock',int(z.errors[z.ini]),'timing',float(k),'estimated errors',int(z.errors[s.argmax()]),
          'four votes',[[a[1] for a in (r[1],r[3])] for r in row[-1]],flush=True)

if __name__=='__main__':
    W=filters()[-1]
    root=Path('trace512')
    (root/'grid510/private').mkdir(mode=0o700,parents=True)
    (root/'auditshift510').symlink_to(Path('auditshift510').resolve(),target_is_directory=True)
    os.chdir(root)
    check((5122009,5121098,5123001,8,8),W)
    check((5122057,5121052,5123002,3,6),W)
