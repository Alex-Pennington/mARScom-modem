# SPDX-License-Identifier: GPL-3.0-or-later
"""Check agreement only through the weak block, then require the original
suffix decode to match two complete proposals. No majority-only delivery."""
from unittest.mock import patch
import map529
import suffix529
from trace529 import root, names, sys, capture
from extend529 import extra


def confirm(stock,rows):
    n = 10*(stock[4]+1)
    if any(not all(r[:2]) or len(r[-1])<n or r[-1][:n]!=rows[0][-1][:n] for r in rows):
        return stock
    for a in rows:
        if not a[2] or a[3]<4*n or a[3]!=4*len(a[-1]):
            continue
        if sum(b[:5]==a[:5] and b[-1]==a[-1] for b in rows)>=2:
            return a
    return stock


def fresh():
    for j in range(4):
        t = [5282401,-3,75,20,1,0,450,2550,'dual','0']
        yield t,1,5291601+j,5282305 if j<2 else 5291701+j
    for j,mode in enumerate(['dual','dual','single','null']):
        ch = 5291801+j
        sign = (-1)**j
        yield [ch,-3,75*sign,20*sign,[.5,2,1,1][j],[6,-6,0,0][j],
               300,2700 if j==0 else 2350,mode,'0'],1,5291901+j,ch if mode=='null' else 5292001+j


def trial(seed,folder):
    with patch.object(map529,'root',folder),patch.object(suffix529,'root',folder), \
            patch.object(suffix529,'decide',confirm):
        digest,rows,traces = map529.read(seed)
        # The earlier unanimity test uses slot 1 for both the word and
        # the full replay comparison. Keep that pair aligned when the
        # two halves agree without the pooled estimate.
        order = names[:len(rows)]
        if len(rows)==4:
            selected = confirm(rows[0],rows[1:])
            if selected is not rows[0]:
                idx = next(i for i,row in enumerate(rows) if row is selected)
                key = names[idx]
                rows[1],rows[idx] = rows[idx],rows[1]
                traces['pooled'],traces[key] = traces[key],traces['pooled']
                order[1],order[idx] = order[idx],order[1]
        print('raw order',seed,order)
        with patch.object(suffix529,'read',return_value=(digest,rows,traces)):
            suffix529.test(seed)


if __name__=='__main__':
    if sys.argv[1]=='check':
        for seed in [5291102,5291104]:
            trial(seed,extra)
        for seed in [4700096,5282803,4710427,5282205,5290601]:
            trial(seed,root)
    elif sys.argv[1]=='fresh':
        for t,order,seed,noise in fresh():
            capture(t,order,seed,noise)
            trial(seed,root)
    else:
        raise ValueError(sys.argv[1])
