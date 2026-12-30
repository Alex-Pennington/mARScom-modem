# SPDX-License-Identifier: GPL-3.0-or-later
"""Test 32 false marker templates on frozen trial decisions."""
from byte603am import (instrument,change,build,run,targets,pack,Path,sys,
                       TemporaryDirectory,math)


def sweep(s):
    s = instrument(s)
    k = '                    for(unsigned x=0;x<256;++x){'
    s = change(s,k,'                    for(int bit=-1;bit<32;++bit)\n'+k)
    k = '                        for(int i=0;i<40;++i)'
    return change(s,k,'                        if(bit>=0)raw^=1ULL<<bit;\n'+k)


def best(values):
    assert len(values)==256 and all(map(math.isfinite,values))
    first,second = sorted(values,reverse=True)[:2]
    return values.index(first),first,first-second


def report(root,d,original):
    build(d,sweep)
    seen = set()
    for t,truth,_ in targets(root):
        seed = t[0]
        seen.add(seed)
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            _,before,_ = run(args,1,Path(tmp)/'control',exe=original)
            _,after,log = run(args,1,Path(tmp)/'audit',exe=d/'probe')
        assert before==after and after[1]==truth
        rows = [l.split()[1:] for l in log if l.startswith('Conditional ')]
        assert len(rows)==33*256
        results = []
        for i in range(33):
            marker = 0x4b65a5b2 ^ (0 if i==0 else 1<<(i-1))
            group = rows[i*256:(i+1)*256]
            for x,(idx,w,_,_) in enumerate(group):
                assert int(idx)==x and int(w)==pack(f'{x:02x}{marker:08x}',0)
            results.append([best([float.fromhex(r[j]) for r in group]) for j in (2,3)])
        base = results[0]
        assert all(v[0]==int(truth[-2:],16) and v[2]>0 for v in base)
        print(seed)
        for j in (0,1):
            gaps = [base[j][1]-r[j][1] for r in results[1:]]
            print('fit' if j==0 else 'prediction','rivals >=',sum(g<=0 for g in gaps),
                  'min gap',round(min(gaps),9),'bit',gaps.index(min(gaps)))
        agree = [(i,f,p) for i,(f,p) in enumerate(results[1:])
                 if f[0]==p[0] and min(f[2],p[2])>0]
        strong = [(i,f,p) for i,f,p in agree if f[2]>=.009376469 and p[2]>=.007440090]
        for name,group in [('agree',agree),('strong',strong)]:
            print(name,len(group),'wrong byte',sum(f[0]!=base[0][0] for i,f,p in group))
    assert seen=={4804461,4808248}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
