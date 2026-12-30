# SPDX-License-Identifier: GPL-3.0-or-later
"""Check source-ranked paired recurrence on the earlier 604fy panel separately."""
from frames604fy import report
from source604hi import indices,edits,classify,h,rake,path,distance,EPS


def choices(t,shared):
    wrong=min((w for w in shared if w!=t),key=lambda w:(-shared[w],w),default=None)
    return (t if t in shared else None),wrong


def evaluate(seed,r):
    t,opts,shared,corr,used,raw=r
    out=[]
    for kind,w in zip(['correct','wrong'],choices(t,shared)):
        if w is None or shared[w]<4:
            print(seed,kind,'absent' if w is None else 'ineligible',shared.get(w,0))
            out.append(None)
            continue
        def trial(train):
            return tuple(path(w,rake(z,used,h.labels(train)))[1] for z in (corr,raw))
        rows=[]
        where=indices(opts,w)
        for i in where:
            train=opts[i][0]
            assert min(trial(train))>EPS
            data=classify([trial(x) for x in edits(train)])
            assert data[-1]==0
            rows.append(data[2])
        out.append(rows)
        print(seed,kind,distance(t,w),shared[w],where,rows,flush=True)
    return out


def summarize(records):
    correct,wrong=([v for v in group if v is not None] for group in zip(*records))
    if not correct or not wrong:
        raise ValueError('need both word classes')
    a=list(map(min,zip(*correct)))
    b=list(map(max,zip(*wrong)))
    return a,b,min(a)-max(b),[sum(x>=12 for v in group for x in v) for group in (correct,wrong)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    records=[]
    report(lambda seed,r:records.append(evaluate(seed,r)))
    assert len(records)==10
    print('min correct, max wrong, gap, at least 12',summarize(records))
