# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected block audit only after grid510, shift510 and auditshift510.
Test four-score agreement outside eligibility without changing the decoder.
Include three consecutive error blocks at EOM 360 on the same draw."""
from grid510 import Grid,cases,np
from auditshift510 import inspect,jobs,ThreadPoolExecutor

def extra():
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(inspect,[(*jobs[-1][:4],j) for j in (5,6)]):print(row)

def audit():
    work=[(*t[:4],i) for t in cases for i in ([0,6] if t[4] else [6])]
    work+=[(5101136,5100111,5106204,-1,6),(5107032,5106103,5108001,8,6),
           (5107189,5106089,5108004,8,6)]
    work+=[(s,f,n,r,6) for s,f,n in [(5107106,5106020,5108002),(5107175,5106014,5108003)] for r in (-1,8)]
    work+=jobs+[(*jobs[-1][:4],i) for i in (5,6)]
    assert len(set(work))==18
    for t in work:
        z=Grid(t,t[-1])
        wins=[]
        for r in (4,12):
            sc=np.stack([z.scores(r,j,j)[:-1] for j in range(3)])
            for v in [sc[1],sc.mean(0)]:
                assert np.count_nonzero(v==v.max())==1
                wins.append(int(v.argmax()))
        final=wins[0] if len(set(wins))==1 else z.ini
        print(t,z.errors[z.ini],z.errors[wins].tolist(),z.errors[final],flush=True)

if __name__=='__main__':audit()
