# SPDX-License-Identifier: GPL-3.0-or-later
from eom_screen import *
from predictive_verify import native,build_native
from collections import Counter
from math import comb
from hashlib import sha256
def spot(t):
    meta,got=native(t)
    _,r,_=decode(t,'0')
    assert r[0][:5]==meta and r[0][-1]==got
def audit():
    build_native()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(spot,list(fresh())[:864:32]))
    print('27 matched')
def summary(rows):
    print(len(rows),Counter(r[1] for r in rows),Counter(r[2] for r in rows))
    for i in range(4):
        c=Counter(r[1][0]+r[1][i] for r in rows)
        w,l=c['ME']+c['WE'],c['EM']+c['EW']
        print(i,Counter(r[1][i] for r in rows),w,l,c['MW']+c['EW'],min(1,2*sum(comb(w+l,j) for j in range(min(w,l)+1))/2**(w+l)))
if __name__=='__main__':
    path=Path('eom471.jsonl')
    rows=list(map(json.loads,path.open()))
    assert [r[0] for r in rows]==[t[:-1] for t in fresh()]
    print(sha256(path.read_bytes()).hexdigest())
    for g in [rows[:864],rows[864:972],rows[972:1068],rows[1068:],rows]:summary(g)
    for t,c,k,a,p,ev in rows:
        if k!='same' or len(set(c))>1:
            print(t,c,k,a[3],p[3],min((v[1] for v in ev if 40*(v[0]+1)<=p[3]),default=None))
