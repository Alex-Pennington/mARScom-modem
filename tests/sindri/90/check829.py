"""Check the 807 gain at all retained timings and compare stock bit identities."""
from collections import Counter
import random
import sys

from timing829 import CASES
from check807 import row, summary, require, read, release
from survey654 import classify


def check(path,*old):
    saved = {(r['task'],r['seed']):r for p in old for r in read(p)
             if (r['task'],r['seed']) in CASES}
    require(len(saved)==len(CASES)==20,'prior roster')
    data_rows = read(path)
    require(len(data_rows)==40,'records')
    seen = set()
    groups = {}
    for i,(task,seed) in enumerate(CASES):
        data = random.Random(seed).randbytes(240)
        x,y = [row(r,task,seed,data) for r in data_rows[2*i:2*i+2]]
        baseline = saved.pop((task,seed))
        require(x['pcm']==y['pcm']==baseline['pcm'] and x['pcm'] not in seen,'pcm')
        seen.add(x['pcm'])
        require(all(x[k]==y[k] for k in ('source','truth','whole','frames','fs','chunks')),'paired')
        for m in ('whole','stream'):
            require(classify(data,x[m][0])==baseline[m],'stock')
        old_blocks = baseline['blocks']
        for block,prior in zip(release(x,data),old_blocks,strict=True):
            require(all(prior[k]==v for k,v in block.items()),'release')
        a,s,b = summary(x,data)
        c,t,d = summary(y,data)
        require(s=={v for u in old_blocks for v in u['bits']},'stock bits')
        filebits = {8*j+k for j,(h,w) in enumerate(zip(bytes.fromhex(x['whole'][0]['hex']),data,strict=True))
                    for k in range(8) if (h^w)>>k&1}
        markers = all(e['sequence']==1 and e['eom'] and e['n']==240
                      for z in (x,y) for m in ('whole','stream') for e in z[m])
        # ended_early is separate from the number of pre-finish records.
        early = all(z['early']==len(z['blocks'])==22 for z in (x,y))
        require((x['ended']=='0')==(seed==8120101 and task.endswith('noise'))
                and x['ended'] in ('0','1'),'stock completion')
        group = ('pure' if task.endswith('pure') else 'early' if 'early' in task
                 else 'late' if 'late' in task else 'center')
        out = groups.setdefault(group,Counter())
        out.update(n=1,stock=int(a),trial=int(c),gain=int(c and not a),loss=int(a and not c),
                   stock_wrong=int(x['stream'][0]['ok'] and bool(s)),
                   trial_wrong=int(y['stream'][0]['ok'] and bool(t)),
                   unresolved=int(x['stream'][0]['ok'] and bool(s) and not c),new_bits=len(t-s),wrong_pass=len(d),marker=int(not markers),
                   fallback=x['fallback']+y['fallback'],release=int(not early or y['ended']!='1'))
        print(seed,group,a,sorted(s),b,c,sorted(t),d,'file xor stock',sorted(filebits^s),
              'quality',x['blocks'][7]['q'],y['blocks'][7]['q'])
    print({k:dict(v) for k,v in groups.items()})
    require(all(not g[k] for g in groups.values() for k in
                ('loss','trial_wrong','unresolved','new_bits','wrong_pass','marker','fallback','release'))
            and groups['pure']['stock']==groups['pure']['trial']==10 and
            all(g['gain']>=g['stock_wrong'] for g in groups.values()),'screen')


if __name__=='__main__':
    check(*sys.argv[1:])
