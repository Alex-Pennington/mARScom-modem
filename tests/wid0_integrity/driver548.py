# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate score support, whitening, carrier and gain for the two misses.
Use a common receiver-derived history nomination, then inspect its rank.
"""
from prune548 import (np, fixtures, original, predict, closed, digits, rank,
                      quadratic, score, reference, process_time)
from cross548 import transfer
from unittest.mock import patch


def examine():
    for number,p,h,signal,noise in fixtures(((5410501,5471003),(5410501,5471004))):
        grid = signal+noise
        bank,old,f,rot,prior = h
        pools,raw = original(p,h,grid)
        start = process_time()
        tables = [predict(z,grid[j]*rot,f,prior) for j,(z,_,_) in zip((1,0,2),bank)]
        union = np.unique(np.concatenate(pools+[closed(q)[0] for q,g in tables]))
        ds = digits((union[:,None]>>np.arange(40))&1)
        pick = int(union[tables[0][0][np.arange(40),ds].sum(1).argmax()])
        assert pick==reference(p.seed,4)
        z = bank[0][0]
        b = p.z if number==5471003 else z
        y = grid[1]*rot
        gains = [quadratic(b,grid[1])*rot[:,None],quadratic(b,y),
                 tables[0][1]@transfer(z,b)]
        for label,g in zip(('original','carrier','history'),gains):
            with patch('prune548.white',lambda n,f:np.eye(n)):
                crop = score(b,y,g,f)
            for name,q in [('full',score(b,y,g)),('crop',crop),('white',score(b,y,g,f))]:
                pool = closed(q)[0]
                d = digits((np.r_[pick,pool][:,None]>>np.arange(40))&1)
                v = q[np.arange(40),d].sum(1)
                lead = v[0]-v[1:][pool!=pick].max()
                r = 1+int((v[1:]>v[0]+1e-8).sum())
                # If listed rivals alone rule out rank one, a lower
                # bound suffices. Otherwise check every closing state.
                exact = False
                if r==1:
                    try:
                        r = 1+sum(rank(q,pick,True,50000,start=s)[0]-1 for s in range(64))
                        exact = True
                    except RuntimeError:
                        pass
                print(number,label,name,'listed',pick in pool,
                      'rank' if exact else 'at least',r,'lead',round(lead,4),flush=True)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    examine()
