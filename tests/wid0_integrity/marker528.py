# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress three-way confirmation on a fade that restored three corrupt deliveries."""
from unittest.mock import patch
from itertools import combinations
from edges528 import powers, rescue528 as r
from capture525 import setup


def trial(seed, noise):
    t, order = setup(4700096)
    calls = []
    run = r.run

    def record(*args, **kwargs):
        digest, sample, logs = run(*args, **kwargs)
        calls.append((sample[1],sample[-1][0]))
        return digest, sample, logs

    with patch.multiple(r, powers=powers, run=record):
        r.trial(t,order,seed,noise)
    ref, stock = calls[0]
    assert all(s == ref for s,a in calls)
    delivered = []
    for i, (_,a) in enumerate(calls):
        if a[1] and a[2] and a[3]==len(ref)*4 and len(a[-1])==len(ref):
            mask = r.unpack(a[-1]) ^ r.unpack(ref)
            print('row',i,'by block',[int(mask[j:j+40].sum()) for j in range(0,len(mask),40)])
            delivered.append((i,mask))
    for (i,a),(j,b) in combinations(delivered,2):
        print('pair',i,j,'differing bits',int((a^b).sum()),'shared errors',int((a&b).sum()))
    if len(delivered)==3 and not stock[2]:
        print('common errors',int(r.np.bitwise_and.reduce([m for i,m in delivered]).sum()),flush=True)


if __name__=='__main__':
    for args in [(4700096,4700096),(5282801,4700096),(5282802,5282902),(5282803,5282903)]:
        trial(*args)
