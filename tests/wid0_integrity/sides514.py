# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablation only. Can a center and two half-sample votes on all old
candidates substitute for an expanded list? No endpoint changes.
Check the eight cached exact controls, both bypass traces and the
fresh repair. On disagreement retain the original unedited word."""
from cross514 import cached,pair,shift,np
from explain514 import case,root,chdir,Grid
from white512 import controls
from lag512 import infer
from spectrum513 import rank

def probe(z):
    k,s,_,_=infer(z,np.eye(2))
    bank=shift(z)
    picks=[]
    for d in [-.5,0.,.5]:
        v,_,_=rank(z,bank(k+d),lambda a:a)
        if not d:assert np.max(abs(v-s))<1e-10
        picks.append(v.argmax())
    choice=picks[0] if len(set(picks))==1 else z.ini
    print(z.key,float(k),int(z.errors[z.ini]),z.errors[picks].tolist(),
          len(set(picks))==1,int(z.errors[choice]),flush=True)

if __name__=='__main__':
    exact=list(controls())
    assert len(exact)==8
    for z in exact:probe(z)
    for n in pair:probe(cached(n))
    with chdir(root):probe(Grid(case,8))
