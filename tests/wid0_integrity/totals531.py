# SPDX-License-Identifier: GPL-3.0-or-later
"""Aggregate paired replay decisions and process costs without exporting data."""
from collections import Counter
from pathlib import Path
import json
import numpy as np


def report(group):
    rows = [json.loads(f.read_text()) for f in sorted(Path('native531',group).glob('[0-9]'*7))]
    assert len(rows)==(15 if group=='check' else 10)
    print(group,len(rows),'eligible',sum(len(r['blocks']) for r in rows),
          'acq / ID on signals',np.sum([r['id'] for r in rows if r['mode']!='null'],axis=0))
    print('errors',max(r['err'] for r in rows),max(r['preerr'] for r in rows))
    print('different from full',[(r['seed'],r['div']) for r in rows if r['div']])
    for key in ('30','31','40','41'):
        counts = Counter()
        total = np.zeros(5,int)
        for r in rows:
            a,x = r['results']['stock']
            b,y = r['results'][key]
            counts[r['mode'],a+b]+=1
            assert len(x)==len(y)
            total += [len(r['blocks'])*int(r['guard'][int(key[1])]),sum(x),sum(y),
                      sum(j>i for i,j in zip(x,y)),sum(j<i for i,j in zip(x,y))]
        print(key,counts,'admitted / errors before / after / worse / better',total)
    if group=='check':
        x = np.array([[r['cost'][k] for k in ['0','3','4']] for r in rows])
        print('median CPU / elapsed / recovery / pre / extra parents / flips / prediction ms / peak KiB')
        print(np.round(np.median(x,axis=0),3))
        print('peak KiB',x[:,:,-1].max(0))
        print('median paired CPU / wall / peak KiB difference',
              np.round(np.median(x-x[:,0:1],axis=0)[:,[0,1,7]],3))
        print('median timed additions per burst',np.median(x[:,:,3:7].sum(2),axis=0))
        print('sum CPU / wall ms',x[:,:,:2].sum(0))


if __name__=='__main__':
    import sys
    report(sys.argv[1])
