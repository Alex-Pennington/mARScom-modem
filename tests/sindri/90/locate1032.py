"""Compare receiver projections without reading the transmitted payload."""
from pathlib import Path
import sys

import numpy as np
from feedback1023 import parse
from fresh1003 import unpack


def metrics(cache,folder,key,suffix='',return_rows=False):
    with (cache/(key+suffix)).open('rb') as f:
        f.seek(240)
        stock = np.frombuffer(f.read(4680),dtype=np.int8).astype(np.int64)
        rows = unpack(f.read(),stock)
    lines = (folder/key).read_text().splitlines()
    # The parser normally also returns a truth sign vector for analysis.
    # Give it constant bits and discard that vector.
    _,order,_,rot,scale,raw = parse(key,lines,[0]*1920,stock,rows)
    for weight in (1,.5):
        x = scale*(rot[:,2].real+weight*rot[:,3].real)
        q = np.pad(np.clip(x,-127,127).astype(int),(0,rows.size-len(raw)))[order]
        values = np.clip(q.sum(1),-127,127)
        if weight==1:
            np.testing.assert_array_equal(q,rows)
            np.testing.assert_array_equal(values,stock)
    if return_rows:
        return rows,q
    return stock,values


def scores(a,b):
    assert a.shape==b.shape==(4680,)
    x,y = (z[:3780].astype(np.int64).reshape(21,180) for z in (a,b))
    return np.stack([(x*y<0).sum(axis=1),abs(x-y).sum(axis=1)])


def check(cache,folder):
    values = []
    for seed in (10030101,10030102):
        for kind in ('intact','noise'):
            key = f'{seed}-{kind}'
            s = scores(*metrics(cache,folder,key))
            values.append(s)
            for row in s:
                print(key,'block7',row[7],'max other',max(np.delete(row,7)),
                      'top',np.flatnonzero(row==row.max()))
    v = np.stack(values)
    for j in (0,1):
        control = v[::2,j].max()
        noisy = v[1::2,j]
        ok = all(r[7]>max(control,max(np.delete(r,7))) for r in noisy)
        print(j,'pass' if ok else 'reject')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
