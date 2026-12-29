"""Reject any new 150S errors, marker failures or wrong passing records."""
from collections import Counter
from hashlib import sha256
import random
import sys

from stream807 import OLD,FRESH,require
from check683 import read
from terminal657 import release


def row(r,task,seed,data):
    require((r['task'],r['seed'])==(task,seed),'roster')
    (label,x), = r['rows']
    require(label=='full' and x['truth']==sha256(data).hexdigest(),'truth')
    require(x['detected']=='3' and x['blocks_equal'],'stream')
    return x


def summary(x,data):
    e, = x['stream']
    bits = bytes.fromhex(e['hex'])
    err = {8*j+k for j,(a,b) in enumerate(zip(bits,data))
           for k in range(8) if (a^b)>>k&1}
    blocks = release(x,data)
    bad = [j for j,b in enumerate(blocks) if b['passed'] and b['wrong']]
    return e['ok'] and bits==data,err,bad


def check(path,prior):
    rows = read(path)
    saved = read(prior)
    require(len(rows)==2*(len(OLD)+len(FRESH)) and len(saved)==len(OLD),'inventory')
    seen = set()
    groups = [Counter(),Counter()]
    for i,(task,seed) in enumerate(OLD+FRESH):
        data = random.Random(seed).randbytes(240)
        x,y = [row(r,task,seed,data) for r in rows[2*i:2*i+2]]
        require(x['pcm']==y['pcm'] and x['pcm'] not in seen and x['whole']==y['whole'],'pair')
        seen.add(x['pcm'])
        if i<len(OLD):
            require(saved[i]['pcm']==x['pcm'],'prior')
        a,s,b = summary(x,data)
        c,t,d = summary(y,data)
        old,new = x['stream'][0],y['stream'][0]
        markers = all(e['sequence']==1 and e['eom'] and e['n']==240 for e in (old,new))
        print(seed,task.split('-')[-1],int(old['ok']),len(s),b,int(new['ok']),len(t),d,
              len(t-s),int(markers),y['early'],y['fallback'])
        groups[int(i>=len(OLD))].update(rows=1,stock=int(a),trial=int(c),
            gain=int(c and not a),loss=int(a and not c),new=len(t-s),wrong_pass=len(d),
            wrong=int(new['ok'] and not c),marker=int(not markers),
            fallback=x['fallback']+y['fallback'])
    print(*map(dict,groups))
    if not groups[1]['gain'] or any(g[k] for g in groups for k in
            ('loss','new','wrong_pass','wrong','marker','fallback')):
        raise SystemExit('stream screen failed')


if __name__=='__main__':
    check(*sys.argv[1:])
