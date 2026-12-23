# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc list audit on the two-error bypass and disjoint gain."""
from auditshift510 import Path,inspect,Grid,np,os
from lag512 import infer
from refine513 import report

def audit(t):
    row = inspect(t)
    z = Grid(t,t[-1])
    k,s,_,_ = infer(z,np.eye(2))
    results = []
    for radius in (4,12):
        scores = np.stack([z.scores(radius,j,j)[:-1] for j in range(3)])
        results.extend(int(v.argmax()) for v in (scores[1],scores.mean(0)))
    print(t,row[1],z.N,int(z.errors[:-1].min()),[int(z.errors[i]) for i in results],
          'short agree',results[0]==results[1],'raw',float(k),report(z,k,lambda a:a),flush=True)

if __name__=='__main__':
    root = Path('bypass513')
    (root/'grid510/private').mkdir(mode=0o700,parents=True)
    (root/'auditshift510').symlink_to(Path('auditshift510').resolve(),target_is_directory=True)
    os.chdir(root)
    audit((5122009,5121098,5134002,8,8))
    audit((5132240,5131066,5133004,3,8))
    audit((5136108,5135113,5137003,3,8))
