"""Count every loss and wrong release separately from completion and fallback."""
from collections import Counter
import random
import sys

from level830 import CASES
from check807 import row, summary, require, read
from survey654 import classify


def run(path):
    rows = read(path)
    require(len(rows)==2*len(CASES),'count')
    seen,unchanged,totals = set(),{},Counter()
    for i,(task,seed) in enumerate(CASES):
        data = random.Random(seed).randbytes(240)
        x,y = [row(r,task,seed,data) for r in rows[2*i:2*i+2]]
        require(all(x[k]==y[k] for k in ('pcm','source','chunks','fs','frames','whole'))
                and x['source']==x['pcm'] and x['pcm'] not in seen,'pair')
        seen.add(x['pcm'])
        suffix = x['chunks'][1:]
        require(len(suffix)==3 and unchanged.setdefault(seed,suffix)==suffix,'outside')
        name = task.split('-')[-1]
        a,s,b = summary(x,data)
        c,t,d = summary(y,data)
        file = classify(data,x['whole'][0])
        marker = all(e['sequence']==1 and e['eom'] and e['n']==240
                     for z in (x,y) for m in ('whole','stream') for e in z[m])
        records = all(z['early']==len(z['blocks'])==22 for z in (x,y))
        tests = dict(loss=int(a and not c),new=len(t-s),wrong=int(y['stream'][0]['ok'] and bool(t)),
                     passed=len(d),fallback=x['fallback']+y['fallback'],marker=int(not marker),
                     release=int(not records or x['ended']=='1' and y['ended']!='1'),
                     clean=int(name in ('intact','pure') and not (a and c and file['ok']
                               and file['shape']=='exact')))
        totals.update(tests)
        totals.update(stock=int(a),trial=int(c),gain=int(c and not a),
                      stock_wrong=int(x['stream'][0]['ok'] and bool(s)))
        print(seed,name,'file',int(file['ok']),file['overlap_bit_errors'],
              'stock',int(x['stream'][0]['ok']),len(s),b,'trial',int(y['stream'][0]['ok']),len(t),d,
              'new',len(t-s),'completion',x['ended'],y['ended'],
              'block7',x['blocks'][7]['q'],y['blocks'][7]['q'])
    print(dict(totals))
    require(not any(totals[k] for k in tests),'level screen failed')


if __name__=='__main__':
    run(*sys.argv[1:])
