# SPDX-License-Identifier: GPL-3.0-or-later
"""Test every extra symbol beyond 17 and 33 using the stored bit metric."""
from collections import Counter
from itertools import combinations
from force604gk import solve,matched,soft_bits,report,h,np,f

FIXED=(17,33)
REST=tuple(i for i in range(40) if i not in FIXED)


def bits(word):
    """Encode in original input order by explicit cyclic state and parity."""
    n=int(word,16)
    # The six high wire bits are the last six inputs to the cyclic encoder.
    state=n>>34
    coded=[]
    for i in [*range(33,-1,-1),*range(39,33,-1)]:
        reg=(state<<1)|((n>>i)&1)
        coded.extend([(reg&taps).bit_count()%2 for taps in (0o155,0o117)])
        state=reg&63
    assert state==n>>34
    return np.array(coded)


def check(word,soft):
    b=bits(word)
    order=np.arange(80)*11%80
    interleaved=b[np.argsort(order)]
    np.testing.assert_array_equal(2*interleaved[::2]+interleaved[1::2],h.labels(word))
    return float((1-2*b)@soft.ravel()[order])


def cover(matches,required):
    # Minimal among these observed winners only. Cap exhaustive enumeration.
    if len(matches)>16:
        raise ValueError('witness budget exceeded')
    for n in range(len(matches)+1):
        for group in combinations(sorted(matches),n):
            if set(required)<=set().union(*(matches[w] for w in group)):
                remaining=set(required)
                for w in group:
                    yield w,sorted(remaining&matches[w])
                    remaining-=matches[w]
                return
    raise ValueError('uncovered choices')


def scan(target,soft):
    labels=h.labels(target)
    ref=check(target,soft)
    results={}
    witnesses={}
    for j in REST:
        w,gap=solve(soft,labels,FIXED+(j,))
        assert abs(ref-check(w,soft)-gap)<1e-8
        assert (w==target and gap==0) or gap< -1e-8
        results[j]=(w,gap)
        if w!=target:
            agree=set(np.flatnonzero(h.labels(w)==labels).tolist())
            assert set(FIXED+(j,))<=agree
            witnesses[w]=agree
    exact=[j for j,(w,gap) in results.items() if w==target]
    assert all(not set(exact)&v for v in witnesses.values())
    return results,exact,list(cover(witnesses,set(REST)-set(exact)))


def evaluate(seed,record):
    if seed not in (4801966,4808102):
        return
    target,_,_,corr,used,raw=record
    exacts=[]
    words=[]
    for name,z in [('native',corr),('flat',raw)]:
        soft=soft_bits(matched(z,used,h.labels(target)))
        rows,exact,proof=scan(target,soft)
        if seed==4808102:
            assert len(exact)==38
        else:
            assert not exact and len({w for w,_ in rows.values()})==11
            print('smallest lead',-max(gap for _,gap in rows.values()))
        print(seed,name,'exact',len(exact),'outcomes',len({w for w,_ in rows.values()}),
              'errors',sorted(Counter(f.fr.t.distance(target,w) for w,_ in rows.values()).items()))
        for w,indices in proof:
            print('witness',f.fr.t.distance(target,w),round(rows[next(j for j in REST
                  if rows[j][0]==w)][1],6),'covers',indices)
        exacts.append(set(exact))
        words.append(rows)
    print('common successes',sorted(set.intersection(*exacts)),
          'equal outputs',sum(words[0][j][0]==words[1][j][0] for j in REST))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
