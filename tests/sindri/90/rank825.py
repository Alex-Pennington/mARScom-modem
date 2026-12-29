"""Compare two observable repeat risk scores with the same support and ties."""
import sys

from check824 import read, require, unpack, rank, CASES, changes, encode


def scores(rows,q):
    # Use the latest scored probe through this frame, including for D1/D2.
    return {'trailing':[(i,x,q[max(t for t in q if t<=f)]) for i,x,f,_,_ in rows],
            'weak':[(i,x,-abs(x)) for i,x,*_ in rows]}


def run(path):
    records = read(path)
    d = next(r for r in records if r['task'].endswith('late-noise'))['blocks'][7]['snapshot']
    support = sorted(i-1260 for i in changes(encode(d['full']),encode(d['truth'])))
    require(support==[40,41,43,46,55,60,63,66,70,76,78,79],'support')
    passed = {}
    for r,key in zip(records,CASES,strict=True):
        require((r['task'],r['seed'])==key,'identity')
        rows,q = unpack(r['blocks'][7])
        if key[0].endswith('pure'):
            require(all(x>0 for i,x,*_ in rows) and all(r[m]['ok'] and
                    r[m]['overlap_bit_errors']==0 for m in ('whole','stream')),'pure')
            continue
        for name,values in scores(rows,q).items():
            w,c,a,b = rank(values,support)
            ok = all(n>0 and 2*s>n for s,n,_ in (a,b))
            print(key[0],name,w,c,a,b,ok)
            passed.setdefault(name,[]).append(ok)
    print('pass',[name for name,tests in passed.items() if len(tests)==3 and all(tests)])


if __name__=='__main__':
    run(*sys.argv[1:])
