"""Attribute the 849 signed path difference to the four native repeats."""
from pathlib import Path
import sys

import accepted849 as prior
from check683 import require, read
from check689 import changes, decode
from rival821 import encode
from verify831 import receive


def cap(x,c=127):
    return min(c,max(-c,x))


def analyze(root,path,record=None):
    old = [r for r in read(path) if r['arm']=='scaled' and r['shift']==-6]
    flips, = [set(r['stock']['errors']) for r in old if r['seed']==8370102]
    expected = iter((1282,1862,-429,1576))

    def observe(root,work,name,data,*,soft_sink):
        file = work/'terms852.txt'
        file.unlink(missing_ok=True)
        exe = {'rx':'modem_rx852','trial':'trial852'}[name]
        result = receive(root,work,exe,data,soft_sink=soft_sink)
        marker,title,*samples = file.read_text().split()
        require((marker,title)==('T663','repeats') and len(samples)==720,'trace')
        values = list(map(int,samples))
        truth = prior.unpack(data)
        a = encode(truth)[1260:1440]
        b = encode([x^(j in flips) for j,x in enumerate(truth)])[1260:1440]
        support = sorted(changes(a,b))
        require(len(support)==22,'support')
        raw = [sum(values[j:j+4]) for j in range(0,720,4)]
        require([cap(x) for x in raw]==soft_sink[7],'native')
        signed = [[(b[j]-a[j])*x for x in values[4*j:4*j+4]] for j in support]
        sums = list(map(sum,signed))
        total = sum(map(cap,sums))
        require(total==next(expected),'849')
        costs = [sum(cap(x,c) for x in sums) for c in sorted({abs(x) for x in sums if x})]
        u = sum(soft_sink[:22],[])
        u[1260:1440] = raw
        err = changes(decode(u)[:1920],truth)
        print(name,'raw',sum(sums),'clamped',total,'slot sums',list(map(sum,zip(*signed))),
              'all four wrong',sum(max(row)<0 for row in signed),
              'saturated +/-',sum(x>127 for x in sums),sum(x< -127 for x in sums),
              'breakpoints',min(costs),max(costs),'uncapped errors',len(err),'same rival',err==flips)
        if record is not None:
            record(name,truth,support,values,sum(soft_sink[:22],[]))
        return result

    saved = prior.receive
    prior.receive = observe
    try:
        prior.run(root,path)
    finally:
        prior.receive = saved
    require(next(expected,None) is None,'coverage')


if __name__=='__main__':
    analyze(Path(sys.argv[1]).resolve(),sys.argv[2])
