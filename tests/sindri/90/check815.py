"""Require the actual output bits of both paths. Error totals are insufficient."""
import sys

from center813 import CASES
from check810 import read, decode, marker, require, changes


def unpack(hextext):
    return [(x>>j)&1 for x in bytes.fromhex(hextext) for j in range(8)]


def check(path,prior):
    for r,p,key in zip(read(path),read(prior),CASES,strict=True):
        b = r['blocks'][7]
        d = b.pop('paths815')
        out = b.pop('outputs815')
        require((r['task'],r['seed'])==key and r==p,'813 identity')
        n = len(d['file_db'])
        require(n in (1,2) and all(len(d['file_'+k])==n for k in ('soft','in','bits')),
                'file attempts')
        require(all(len(d['stream_'+k])==24 for k in ('soft','in','db')),'stream')
        f,s = d['file_in'][-1],sum(d['stream_in'],[])
        require(s[:1620]==b['snapshot']['soft'] and len(s)==4320 and len(f)>=3960,'extent')
        ref = b['truth813']
        file,stream = unpack(out['whole']),unpack(out['stream'])
        require(len(file)==len(stream)==1920 and d['file_bits'][-1][:1920]==file,'output')
        for u,bits in ((s,stream),(f,file)):
            decoded = decode(u)
            require(decoded[:1920]==bits and marker(decoded)==1920,'native replay')
        soft, = d['alt_soft']
        alt, = d['alt_in']
        require(len(soft)==720 and len(alt)==180,'treatment')
        soft_ref = d['file_soft'][-1][5040:5760]
        target = f[1260:1440]
        swap = decode(s[:1260]+alt+s[1440:])
        print(r['seed'],r['task'].split('-')[-1],n,d['file_db'][-1][0],d['stream_db'][7][0],
              len(changes(soft_ref,d['stream_soft'][7])),len(changes(target,s[1260:1440])),
              len(changes(soft_ref,soft)),len(changes(target,alt)),
              len(changes(ref,file)),len(changes(ref,stream)),len(changes(ref,swap[:1920])),
              len(changes(file,swap[:1920])),marker(swap),sorted(changes(file,stream)))
        require(soft==soft_ref and alt==target and file==swap[:1920] and marker(swap)==1920,
                'single-block explanation failed')


if __name__=='__main__':
    check(*sys.argv[1:])
