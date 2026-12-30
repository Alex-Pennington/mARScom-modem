# SPDX-License-Identifier: GPL-3.0-or-later
"""Vary projected feedback together, leaving column three unchanged."""
from disjoint1066 import Path,sys,Random,metrics,survivors,rolling,packed,bound,unpacked
from locate1032 import np,unpack,parse


def check(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        cache = (folder/(key+'.cache')).read_bytes()
        v = np.frombuffer(cache[240:4920],dtype=np.int8).astype(np.int64)
        stock,half = metrics(folder,folder,key,'.cache',True)
        np.testing.assert_array_equal(stock,unpack(cache[4920:],v))
        _,order,_,rot,scale,raw = parse(key,(folder/key).read_text().splitlines(),
                                        [0]*1920,v,stock)
        def project(w):
            x = scale*(rot[:,2].real+w*rot[:,3].real)
            return np.pad(np.clip(x,-127,127).astype(int),(0,stock.size-len(raw)))[order]
        for w,ref in [(1,stock),(.5,half)]:
            np.testing.assert_array_equal(project(w),ref)
        _,groups = survivors(stock,half)
        new = []
        for w in (.25,.75):
            a = project(w)
            a[:,3] = stock[:,3]
            new.append(packed(rolling(a)))
        truth = Random(seed).randbytes(240)
        assert truth==cache[:240]
        for additions in ([],new[:1],new[1:],new):
            pool = groups[3].union(additions)
            stable = pool.intersection(*groups[:3])
            result = bound(unpacked(truth),[unpacked(w) for w in pool])
            def errors(w):
                return sum((a^b).bit_count() for a,b in zip(truth,w,strict=True))
            print(seed,'add',list(map(errors,additions)),'bound',result[:2],
                  'absent',len(result[2]),'stable',sorted(map(errors,stable)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
