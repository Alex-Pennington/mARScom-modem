# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound gain-bearing tasks from the public roster and the #39 cell counts."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from bridge726 import require
from payload_audit import group
from pool_worker import tasks
from slots894 import LOSS, cells
from transfer875 import LANES, primary


def certify(A, need, selected, packing, matching):
    """Check integer witnesses. Each supported cell has one free slot per task."""
    require(A.ndim == 2 and np.all((A==0)|(A==1)), 'nonbinary incidence')
    for vector in (selected,packing):
        require(np.all((vector==0)|(vector==1)), 'nonbinary certificate')
    require(np.all(A @ selected >= need), 'insufficient slots')
    require(np.all(A.T @ packing <= 1), 'packing overlap')
    require(need @ packing == selected.sum(), 'minimum not certified')
    gain_rows = np.repeat(np.arange(len(need)), need)
    require(len(matching)==len(gain_rows) and len(set(matching))==len(matching)
            and all(0<=t<A.shape[1] and A[i,t] for i,t in zip(gain_rows,matching)),
            'invalid maximum')
    return int(selected.sum()),len(matching)


def solve(A,need):
    def optimize(c,M,low,high):
        result = milp(c,integrality=1,bounds=Bounds(0,1),
                      constraints=LinearConstraint(M,low,high), options={'time_limit':10})
        require(result.success,'no integer witness')
        return np.rint(result.x).astype(int)
    use = optimize(np.ones(A.shape[1]),A,need,np.inf)
    pack = optimize(-need,A.T,-np.inf,1)
    match = maximum_bipartite_matching(csr_matrix(np.repeat(A,need,axis=0)),perm_type='column')
    return certify(A,need,use,pack,match),int(pack.sum())


def run(body):
    data = primary(body)[1]
    cells(data)  # Check roster, pilot exclusion, loss identity and all cell counts.
    for lane,arch in LANES.items():
        demand = {k:c['WEE'] for k,c in data.items() if k[0]==lane and c['WEE']}
        keys = list(demand)
        matrix,seen,reserved = [],Counter(),[]
        for name,_,rows in tasks(arch):
            slots = set()
            for row in rows:
                if group(row)!='primary':
                    continue
                seed,snr,hz,_,lag,power,lo,hi,_,_ = row
                key = lane,snr,(lag,power,lo,hi,hz)
                seen[key] += 1
                if seed==LOSS:
                    reserved.append(name)
                elif key in demand:
                    require(key not in slots,'two slots per cell in a task')
                    slots.add(key)
            if slots:
                matrix.append([int(k in slots) for k in keys])
        require(reserved==(['batch-0431'] if lane=='arm' else []),'reserved loss')
        require(seen=={k:sum(v.values()) for k,v in data.items() if k[0]==lane},'counts')
        A = np.asarray(matrix,dtype=int).T
        bounds,packing = solve(A,np.array(list(demand.values())))
        print(lane,'primary',sum(seen.values()),'eligible',len(matrix),'cells',len(keys),
              'largest',A.sum(axis=0).max(),'packed cells',packing,'bounds',bounds)


if __name__ == '__main__':
    run(Path(sys.argv[1]).read_text())
