"""Exchange two coded sums on the saved histories only. No delivery rule."""
from pathlib import Path
import sys

import numpy as np
from feedback1023 import parse
from fresh1003 import records, grade


def check(cache,folder,regions=()):
    expected = {'10030101-noise':(25,25),'10030102-noise':(14,26)}
    for key,truth,stock,rows in records(cache):
        lines = (folder/key).read_text().splitlines()
        _,order,signs,rot,scale,raw = parse(key,lines,truth,stock,rows)
        def metrics(weight):
            x = scale*(rot[:,2].real+weight*rot[:,3].real)
            q = np.pad(np.clip(x,-127,127).astype(int),(0,rows.size-len(raw)))[order]
            if weight==1:
                np.testing.assert_array_equal(q,rows)
            return np.clip(q.sum(1),-127,127)
        def errors(v):
            return tuple(grade(truth,v[:,None],[1])[1:])
        np.testing.assert_array_equal(metrics(1),stock)
        half = metrics(.5)
        assert stock.shape==half.shape==(4680,)
        assert errors(stock)==expected.get(key,(0,0)) and errors(half)==(0,0)
        for name,idx in regions or [('pair',np.arange(1416,1418))]:
            mask = np.zeros(4680,bool)
            mask[idx] = True
            local,other = np.where(mask,half,stock),np.where(mask,stock,half)
            np.testing.assert_array_equal(local+other,stock+half)
            if regions:
                print(key,name,'only',errors(local),'except',errors(other),flush=True)
            else:
                print(key,'signed',*[list(map(int,x[idx]*signs[idx])) for x in (stock,half)],
                      'only sites',errors(local),'except sites',errors(other),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
