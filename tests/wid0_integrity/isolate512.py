# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate filter timing from whitening at the chosen lag on the
original split and both disjoint failures. Post hoc only."""
from lag512 import infer,filters,Grid,target,np,estimated
from white512 import controls
import os

def audit(z,F):
    k,s,shift,_=infer(z,F[-1])
    A=shift(k)
    fields=[]
    for v in [estimated(z,F[0],A),estimated(z,F[1],A),s]:
        t=v[z.errors[:-1]==0].max()
        fields.append([int(z.errors[v.argmax()]),int((v>t).sum()),round(float(v[z.errors[:-1]>0].max()-t),7)])
    print(z.key,float(k),fields,flush=True)

if __name__=='__main__':
    F=filters()
    audit(Grid(target,4),F)
    os.chdir('trace512')
    audit(Grid((5122009,5121098,5123001,8),8),F)
    audit(Grid((5122057,5121052,5123002,3),6),F)
