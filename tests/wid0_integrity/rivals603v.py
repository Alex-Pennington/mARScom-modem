# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound the number of better WID 0 paths after arbitrary paired symbol erasures."""
from itertools import combinations
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from list514 import digits
from omit603u import rank
from state603f import metric_table, score
import truth603q
from truth603q import change


def rivals(table,word,eps):
    """List strict same-state winners using an exact best suffix at each node."""
    n = len(table)
    state = word>>(n-6)
    target = score(table,(word<<6)|state)
    upper = np.full((n+1,64),-np.inf)
    upper[n,state] = 0
    for j in reversed(range(n)):
        upper[j] = (table[j]+np.repeat(upper[j+1],2)).reshape(2,64).max(axis=0)

    def walk(j,s,cost,w):
        if cost+upper[j,s] < target-eps:
            return
        if j==n:
            if s==state and cost>target+eps:
                yield w
            return
        for bit in (0,1):
            reg = s|(bit<<6)
            yield from walk(j+1,reg>>1,cost+table[j,reg],w|(bit<<j))
    return list(walk(0,state,0.,0))


def contributions(soft,word,other):
    words = np.asarray([word,*other],dtype=np.int64)
    coded = digits((words[:,None]>>np.arange(40))&1)
    key = np.empty(80)
    key[np.arange(80)*11%80] = soft.ravel()
    terms = (1-2*(coded>>1))*key[::2]+(1-2*(coded&1))*key[1::2]
    table = metric_table(soft)
    direct = score(table,(words<<6)|(words>>34))
    np.testing.assert_allclose(terms.sum(axis=1),direct,rtol=1e-12,atol=1e-10)
    return terms[1:]-terms[0]


def bounds(delta,eps):
    gap = delta.sum(axis=1)
    assert np.all(gap>eps)
    robust = (gap-np.maximum(0,np.sort(delta,axis=1)[:,-2:]).sum(axis=1)>eps).sum()
    counts = [int(np.count_nonzero(gap-delta[:,i]-delta[:,j]>eps))
              for i,j in combinations(range(delta.shape[1]),2)]
    assert robust<=min(counts)
    return robust,min(counts),sum(c>=24 for c in counts)


def instrument(s):
    key = 'inline std::vector<int> walsh_recover('
    s = change(s,key,'inline thread_local std::vector<double> ax603,bx603;\n'+key)
    key = '            // A corrupt first codeword can bias the decision-directed rescore.'
    s = change(s,key,'            ax603=s1; bx603=s2;\n'+key)
    key = '                int all=41, top=41;'
    return change(s,key,key+r'''
                if(increment!=11)std::abort();
                std::fprintf(stderr,"Rival603 %llu",truth);
                for(int j=0;j<40;j++)
                    std::fprintf(stderr," %a %a %a %a",s1[j],s2[j],ax603[j],bx603[j]);
                std::fputc('\n',stderr);
''')


def analyze(seed,log,base,top):
    row, = [l.split() for l in log if l.startswith('Rival603 ')]
    word = int(row[1])
    soft = np.array(list(map(float.fromhex,row[2:]))).reshape(40,2,2)
    scale = np.abs(soft).sum(axis=2).sum(axis=0)/80
    assert np.all(scale>0)
    blend = (soft/scale[None,:,None]).sum(axis=1)
    r,_,eps = rank(blend,word)
    assert r=={4907378:1467,4900245:18}[seed]
    other = rivals(metric_table(blend),word,eps)
    assert len(set(other))==len(other)==r-1
    delta = contributions(blend,word,other)
    print('bound',seed,r,*bounds(delta,eps),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with patch.object(truth603q,'SEEDS',(4907378,4900245)):
        truth603q.check(*map(Path,sys.argv[1:]),instrument,analyze)
