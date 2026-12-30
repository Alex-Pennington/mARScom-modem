# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed teacher controls against the complete stored comparison pool."""
from symbols604ge import h,np,matched,soft_bits,report,decode
from union604fv import pools


def scores(labels,metric):
    symbol=metric[np.arange(40),labels].sum(axis=1)
    soft=soft_bits(metric)
    signs=np.array([[1,1],[1,-1],[-1,1],[-1,-1]])
    bit=(signs[labels]*soft).sum(axis=(1,2))
    return symbol,bit


def grade(values):
    # Reference is appended after freezing all blind options.
    gap=values[-1]-values[:-1].max()
    return int((values[:-1]>values[-1]).sum()),int((values[:-1]==values[-1]).sum()),float(gap)


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    pool=set(pools(options)['union'])|{t for t,_,_ in options}
    words=sorted(pool-{target})+[target]
    labels=np.array([h.labels(w) for w in words])
    assert (target in pool)==(seed!=4801966)
    for col,(name,obs) in enumerate([('native',corr),('flat',raw)],1):
        direct_wins=bit_wins=losses=0
        for idx in (0,384,768,1152,None):
            teacher=options[idx][0] if idx is not None else target
            metric=matched(obs,used,h.labels(teacher))
            symbol,bit=scores(labels,metric)
            result=decode(teacher,obs,used)
            if idx is not None:
                assert result==options[idx][col] and result in pool
                assert abs(bit[words.index(result)]-bit.max())<1e-8
                direct_ok=grade(symbol)[2]>0
                bit_ok=grade(bit)[2]>0
                assert not grade(symbol)[1] and not grade(bit)[1]
                direct_wins+=int(direct_ok)
                bit_wins+=int(bit_ok)
                losses+=int(bit_ok and not direct_ok)
                assert (bit_ok and not direct_ok)==(seed==4904698 and col==2 and idx==1152)
                assert bit_ok==(result==target)
                if seed==4808152:
                    assert direct_ok==(idx==1152)
            elif seed==4801966:
                assert (grade(symbol)[0],grade(bit)[0])==[(7,63),(10,69)][col-1]
            # Exact-training outcome need not be a stored proposal.
            print(seed,name,idx,int(target in pool),len(pool),*grade(symbol),*grade(bit),
                  int(result in pool),flush=True)
        expected={4808152:(1,0,0),4808102:(4,0,0),4902794:(1,1,0),
                  4801966:(0,0,0),4904698:((1,1,0) if col==1 else (2,3,1)),
                  4904735:(3,0,0)}
        assert (direct_wins,bit_wins,losses)==expected.get(seed,(4,4,0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
