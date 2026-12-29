"""Check the 400 surviving split pairs, sharing re-encoded bounds within each timing."""
from ast import literal_eval
from collections import Counter
import re
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from block1001 import closest
from cone993 import cheapest, encode, flip, read, unpack
from thirds999 import design, grade


def propose(mat):
    if not len(mat):
        return 'try', [80]*13
    # Using total 12 and fixed exterior, each row lists all vertex costs.
    v = 12*mat[:,:12]+mat[:,12:]
    r = linprog([0]*12+[-1], A_ub=np.column_stack([-v,np.ones(len(v))]),
                b_ub=np.zeros(len(v)), A_eq=[[1]*12+[0]], b_eq=[1],
                bounds=[(0,None)]*12+[(None,None)])
    assert r.success
    if r.x[-1] <= 1e-8:
        # Count an exclusion only after checking the full integer inequality.
        a = -r.ineqlin.marginals
        for s in (10,100,1000,10000,100000,1000000,10000000):
            k = np.rint(a*s).astype(np.int64)
            if min(k) >= 0 and any(k) and max(k @ v) <= 0:
                z = [sum(int(b)*int(x) for b,x in zip(k,col,strict=True)) for col in mat.T]
                h = 12*max(z[:12])+z[12]
                assert h <= 0
                return ('strict' if h < 0 else 'nonpositive'), None
        return 'unverified', None
    z = 960*r.x[:12]
    w = np.floor(z).astype(int)
    w[np.argsort(w-z)[:960-sum(w)]] += 1
    assert min(w) >= 0 and sum(w) == 960
    return 'try', w.tolist()+[80]


def load(held, cache, key):
    truth,v = read(held,key)
    return truth,unpack((cache/key).read_bytes(),v)


def project(pool, a, b):
    if not pool:
        return []
    p = np.array(pool)
    left, middle, end = p[:,a-630], p[:,b-630], p[:,90]
    return np.column_stack([left,middle-left,end-middle,p[:,91,0]])


def run(held,cache,i):
    truth, rows = load(held,cache,f'9680101-{i}')
    control, exact = load(held,cache,f'9680102-{i}')
    coded = np.array(list(encode(truth)))
    pool, seen = [], set()
    counts = Counter()
    pending = []
    for a,b in product(range(633,649), range(670,695)):
        starts = (630,a,b,720)
        x = design(rows, starts)
        rel = 2*(1-2*coded[:,None])*x[:3840]
        status = 'limit'
        for trial in range(80):
            mat = project(pool,a,b)
            status,w = propose(mat)
            if w is None:
                break
            gap,bits = closest(rel,630,720,w)
            if gap > 0:
                gap,bits,_ = cheapest(truth,x[:3840],w)
                if gap > 0:
                    own = grade(truth,x,w)
                    other = grade(control,design(exact,starts),w)
                    print('fit',i,a,b,w,own,other,flush=True)
                    status = 'fit'
                    break
            if tuple(bits) in seen:
                status = 'rounding'
                break
            seen.add(tuple(bits))
            diff = np.array(list(encode(flip(truth,bits))))-coded
            d = (2*diff[:,None]*rows[:3840]).reshape(1920,2,4).sum(axis=1)
            record = np.zeros((92,4),dtype=np.int64)
            record[1:91] = d[630:720].cumsum(axis=0)
            record[91,0] = d[:630].sum()+d[720:].sum()
            vec = project([record],a,b)[0]
            assert np.array_equal(vec, 2*diff @ x[:3840]) and vec @ w == gap
            pool.append(record)
        if status not in ('strict','nonpositive','fit'):
            pending.append((a,b))
        else:
            counts[status] += 1
    for a,b in pending:
        status,_ = propose(project(pool,a,b))
        if status not in ('strict','nonpositive'):
            print('open',i,a,b,status)
            status = 'open'
        counts[status] += 1
    assert sum(counts.values()) == 400
    print('final',i,len(pool),counts,flush=True)


def summarize(path):
    fits = {0: {}, 1: {}}
    for line in path.read_text().splitlines():
        if not line.startswith('fit '):
            print(line)
            continue
        _, i, a, b, tail = line.split(maxsplit=4)
        parts = re.fullmatch(r'(\[.*?\]) (\(.*?\)) (\(.*?\))', tail)
        w, x, y = map(literal_eval, parts.groups())
        assert sum(w) == 1040 and x[0] > 0 and x[2] == 0
        key = int(a), int(b)
        assert key not in fits[int(i)]
        fits[int(i)][key] = w, x, y
    for i, group in fits.items():
        print('timing', i, 'fits', len(group))
        print('target rolling exact, control rolling exact, control terminal exact',
              Counter((x[1] == 0, y[1] == 0, y[2] == 0) for w,x,y in group.values()))
        clean = [(min(x[0],y[0]),-a,-b,w,x,y) for (a,b),(w,x,y) in group.items()
                 if y[0] > 0 and y[1] == y[2] == 0]
        if clean:
            print('largest smaller terminal gap, negated split indices, weights, grades',
                  max(clean))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1] == 'summary':
        summarize(Path(sys.argv[2]))
    else:
        for i in (0,1):
            run(*map(Path,sys.argv[1:]),i)
