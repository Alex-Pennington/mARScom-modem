# SPDX-License-Identifier: GPL-3.0-or-later
"""Symmetric leave-one-column-stock projection on fixed 150S traces."""
from weight1067 import (np,unpack,parse,metrics,survivors,packed,rolling,
                        Path,sys,Random)


def columns(src,folder,key,suffix):
    cache = (src/(key+suffix)).read_bytes()
    v = np.frombuffer(cache[240:4920],dtype=np.int8).astype(np.int64)
    stock,half = metrics(src,folder,key,suffix,True)
    np.testing.assert_array_equal(stock,unpack(cache[4920:],v))
    _,order,_,rot,scale,raw = parse(key,(folder/key).read_text().splitlines(),
                                    [0]*1920,v,stock)
    def project(w):
        x = scale*(rot[:,2].real+w*rot[:,3].real)
        return np.pad(np.clip(x,-127,127).astype(int),(0,stock.size-len(raw)))[order]
    for w,ref in [(1,stock),(.5,half)]:
        np.testing.assert_array_equal(project(w),ref)
    return stock,half,project(.25)


def symmetric(stock,half,quarter):
    donors,groups = survivors(stock,half)
    old = set.intersection(*groups)
    additions = []
    for j,g in enumerate(groups):
        a = quarter.copy()
        a[:,j] = stock[:,j]
        w = packed(rolling(a))
        additions.append(w)
        g.add(w)
    new = set.intersection(*groups)
    assert old<=new
    return old,new,additions


def check(src,folder,key,suffix):
    columns3 = columns(src,folder,key,suffix)
    old,new,additions = symmetric(*columns3)
    truth = Random(int(key.split('-')[0])).randbytes(240)
    assert (src/(key+suffix)).read_bytes()[:240]==truth
    def errors(w):
        return sum((a^b).bit_count() for a,b in zip(w,truth,strict=True))
    print(key,'stock/half',[errors(packed(rolling(x))) for x in columns3[:2]],
          'before',sorted(map(errors,old)),'after',sorted(map(errors,new)),
          'added',list(map(errors,additions)),flush=True)
    return new=={truth}


def cases(other,src,folder,fresh):
    for seed in (9680101,9680102):
        yield other,other,f'{seed}-0','.cache'
    for seed in (10030101,10030102):
        yield src,folder,f'{seed}-noise',''
    for seed in (10500101,10500102):
        yield fresh,fresh,f'{seed}-0','.cache'
    for seed in (10030101,10030102):
        yield src,folder,f'{seed}-intact',''


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    results = [check(*row) for row in cases(*map(Path,sys.argv[1:]))]
    print('exact singleton',sum(results),'of',len(results))
