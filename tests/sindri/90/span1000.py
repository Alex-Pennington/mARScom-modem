"""Shortest fixed-weight conflict inside 632..653 for paths rejoining by 654."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from cone993 import PINS, encode, flip, metric, read, unpack

LO, END = 632, 654


def enumerate_masks():
    # Last six input differences must be zero to rejoin the same state.
    ids = np.arange(1, 1 << (END-LO-6), dtype=np.int64)
    state = np.zeros_like(ids)
    cols = []
    for j in range(END-LO):
        state = (state >> 1) | (((ids >> j)&1) << 6)
        for tap in (0x5b,0x79):
            cols.append(sum((state >> k)&1 for k in range(7) if tap >> k & 1) % 2)
    assert np.all((state >> 1) == 0)
    return ids, np.column_stack(cols)


def vectors(held, cache, key, code):
    truth, v = read(held, key)
    rows = unpack((cache/key).read_bytes(), v)[:3840]
    rel = 2*(1-2*np.array(list(encode(truth))))[:,None]*rows
    return truth, rows, code @ rel[2*LO:2*END]


def check(truth, rows, costs, idx):
    bits = [LO+j for j in range(END-LO-6) if ((idx+1) >> j)&1]
    rival = flip(truth, bits)
    full = [metric(rival,v)-metric(truth,v) for v in rows.T.tolist()]
    assert full == costs[idx].tolist()
    return bits


def fit(data, selected):
    costs = data[2]
    w = [1]*4
    active = []
    for _ in range(32):
        gaps = costs[selected] @ w
        idx = int(selected[gaps.argmin()])
        if min(gaps) > 0:
            check(*data,idx)
            return w, int(min(gaps))
        assert idx not in active
        active.append(idx)
        a = costs[active]
        r = linprog([0]*4+[-1], A_ub=np.column_stack([-a,np.ones(len(a))]),
                    b_ub=np.zeros(len(a)), A_eq=[[1]*4+[0]], b_eq=[1],
                    bounds=[(0,None)]*4+[(None,None)])
        assert r.success
        if r.x[-1] <= 0:
            for scale in range(1,100001):
                k = np.rint(-scale*r.ineqlin.marginals).astype(np.int64)
                if min(k) >= 0 and any(k) and max(k @ a) <= 0:
                    proof = [(int(m),check(*data,j)) for j,m in zip(active,k) if m]
                    print('excluded',proof,(k @ a).tolist())
                    return None
            raise ValueError('no exact bound')
        w = np.rint(100000*r.x[:4]).astype(int).tolist()
    raise ValueError('inconclusive')


def search(ids, data):
    pending = [(LO,END)]
    seen, conflicts = set(), []
    while pending:
        lo, end = pending.pop()
        if (lo,end) in seen or end-lo <= 6:
            continue
        seen.add((lo,end))
        selected = np.flatnonzero(((ids >> (end-6-LO)) == 0) &
                                  ((ids & ((1 << (lo-LO))-1)) == 0))
        assert len(selected) == (1 << (end-lo-6))-1
        result = fit(data,selected)
        print(lo,end-1,len(selected),result)
        if result is None:
            conflicts.append((end-lo,lo,end-1))
            pending.extend([(lo+1,end),(lo,end-1)])
        # A passing interval proves feasibility for every contained interval.
    print('shortest', [p for p in conflicts if p[0] == min(conflicts)[0]])


def run(held, cache):
    ids, code = enumerate_masks()
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            print(key)
            search(ids, vectors(held,cache,key,code))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
