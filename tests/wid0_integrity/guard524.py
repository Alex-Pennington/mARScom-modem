# SPDX-License-Identifier: GPL-3.0-or-later
"""Restrict endpoint-confirmed union to supported two-path fits.
Use cached private preambles from union524. Archived holdout enriched
for repairs. Never use the seed, path label or reference in the rule."""
import fit524
from fit524 import read,basis,profile
from union524 import pre,check,jobs
import sys


def allow(payload):
    p=pre/f'{payload}.pre'
    if not p.stat().st_size:
        return False
    d,_,chips,y=read(payload)
    k,one,two=basis(chips,d)
    single=profile(y[:,k],one)[0][:,0].sum(1)
    dual=profile(y[:,k],two)[0].sum(2)
    selected=dual.sum(0).argmin()
    return bool((dual[:,selected]<single).all())


def apply(row):
    fields=row.split()
    payload=int(fields[1])
    errors=eval_errors(row.split('errors [')[1].split(']')[0])
    accepted=allow(payload)
    print(payload,'two-path',int(accepted),'stock / union / guarded',
          fields[7][0]+fields[7][2]+fields[7][2 if accepted else 0],
          errors[0],errors[-1],errors[-1] if accepted else errors[0],flush=True)


def eval_errors(s):
    return [None if v=='None' else int(v) for v in s.split(', ')]


if __name__=='__main__':
    fit524.root=pre
    if sys.argv[1]=='archive':
        old=list(jobs())
        for seed in [4710175,4710365,4710420,4710436,4710427]:
            t=old[seed-4710001].copy()
            t[0]=seed
            check(t,0,seed)
    elif sys.argv[1]=='apply':
        for line in sys.stdin:
            apply(line)
    else:
        raise ValueError('archive or apply')
