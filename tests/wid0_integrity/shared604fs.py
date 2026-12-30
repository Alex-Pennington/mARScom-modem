# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare same-label agreement to marginal counts on the fixed 604fr cases."""
from collections import Counter
import options604fr as fr

# Per seed: training, native and flat summaries (unique, min distance, exact,
# maximum frequency) and number of labels with both outcomes exact.
CONTROL=((1536,0,1,1),(1,0,1536,1536),(1,0,1536,1536),1536)
EXPECTED={
    4800329:((1536,10,0,1),(126,0,553,553),(139,0,731,731),535),
    4909562:((1536,8,0,1),(125,0,245,603),(122,0,248,552),216),
    4806492:CONTROL,4904729:CONTROL,
}


def compare(target,options):
    native=Counter(x for _,x,y in options)
    flat=Counter(y for _,x,y in options)
    shared=Counter(x for _,x,y in options if x==y)
    def wrong_leaders(counts):
        peak=max((n for x,n in counts.items() if x!=target),default=0)
        return {x for x,n in counts.items() if x!=target and n==peak}
    n,f,w=map(wrong_leaders,(native,flat,shared))
    common=shared[target]
    rank=None if not common else 1+sum(n>common for n in shared.values())
    ties=sum(n==common for n in shared.values())
    return dict(agree=sum(shared.values()),distinct=len(shared),exact=common,
                best_wrong=max((shared[x] for x in w),default=0),rank=rank,
                tied_at_truth=ties,success=(rank==1 and ties==1),
                wrong_mode_overlap=len(n&f),all_three=len(n&f&w),
                wrong_counts=sorted((native[x],flat[x],shared[x],fr.t.distance(x,target))
                                    for x in n|f|w))


def report():
    a=fr.a
    original=fr.audit
    checked=set()
    def verify(seed,j,ref,row,trace):
        original(seed,j,ref,row,trace)
        options=[tuple(line.split()[1:]) for line in trace if line.startswith('Option ')]
        target=ref[10*j:10*j+10]
        result=compare(target,options)
        assert (*fr.summarize(target,options),result['exact'])==EXPECTED[seed]
        assert seed not in checked
        checked.add(seed)
        print('same label',seed,result,flush=True)
    with a.patch.object(fr,'audit',verify):
        fr.report()
    assert checked==set(EXPECTED)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
