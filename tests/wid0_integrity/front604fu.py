# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen Pareto coverage of exact shared WID 0 words. No receiver output."""
from collections import Counter
import held604ft as h
from held604ft import fr, np
from options604fr import a, p


def choose(root,seen,salt='604fu',take=1):
    archive,_=a.audit(root,seen)
    extra=[]
    for order in (1,2):
        for label in ('WWW','EEE'):
            group=[]
            for seed,r in archive.items():
                args,truth,arms=r
                if seed in seen or (1 if seed<4900016 else 2)!=order:
                    continue
                if args[1]!=-5 or len(truth)<40 or arms[0][:4]!=[1,1,1,4*len(truth)] or arms[0][5]:
                    continue
                if a.score(r)!=label or (label=='WWW' and truth[20:30]==arms[0][-1][20:30]):
                    continue
                group.append(args[:9])
            key=lambda u:a.sha256(f'{salt}-{u[0]}'.encode()).digest()
            assert 0<take<=len(group)
            extra.extend((order,t) for t in sorted(group,key=key)[:take])
    return archive,extra


FRESH=[(1,[4808152,-5,75,20,2,6,300,2350,'dual']),
       (1,[4802150,-5,75,20,2,0,450,2550,'dual']),
       (2,[4902794,-5,75,20,2,-6,300,2350,'dual']),
       (2,[4905700,-5,75,20,1,6,300,2700,'dual'])]
KNOWN=[case for case in p.FRESH if case[1][0] in (4800329,4909562)]
WRONG={case[1][0] for case in KNOWN+FRESH[::2]}


def frontier(counts,scores):
    """Keep exact ties. Higher counts and larger gain scores are preferred."""
    if set(counts)!=set(scores) or not all(np.isfinite(s) for s in scores.values()):
        raise ValueError('incomplete or nonfinite scores')
    by_count={}
    for x,n in counts.items():
        if n<=0:
            raise ValueError('positive support required')
        by_count.setdefault(n,[]).append(x)
    result=set()
    best=-np.inf
    for n in sorted(by_count,reverse=True):
        words=by_count[n]
        peak=max(scores[x] for x in words)
        if peak>best:
            result.update(x for x in words if scores[x]==peak)
            best=peak
    return result


def outcome(target,counts,front):
    status='absent' if target not in counts else 'dominated' if target not in front else 'kept'
    if not front:
        return status,'empty'
    if len(front)>1:
        return status,'ambiguous'
    return status,'exact singleton' if target in front else 'wrong singleton'


def extract(seed,j,ref,row,trace):
    fr.audit(seed,j,ref,row,[s for s in trace if not s.startswith('C603 ')])
    words=[tuple(s.split()[1:]) for s in trace if s.startswith('Option ')]
    target=ref[20:30]
    assert (target!=row[-1][20:30])==(seed in WRONG)
    counts=Counter(x for _,x,y in words if x==y)
    stats=fr.summarize(target,words)
    if seed in h.EXPECTED:
        assert (*stats,counts[target])==h.EXPECTED[seed]
    corr,used=h.observations(trace)
    return target,words,counts,corr,used


def evaluate(seed,record):
    target,words,counts,corr,used=record
    scores={x:float(h.score(x,corr,used).sum()) for x in counts}
    front=frontier(counts,scores)
    # Independent definition by direct comparison, including equal-valued words.
    assert front=={x for x in counts if not any(
        counts[y]>=counts[x] and scores[y]>=scores[x]
        and (scores[y]>scores[x] or counts[y]>counts[x]) for y in counts)}
    ranks=None if target not in counts else (
        1+sum(n>counts[target] for n in counts.values()),
        1+sum(s>scores[target] for s in scores.values()))
    if seed in (4800329,4909562):
        assert (sum(counts.values()),len(counts),ranks)=={
            4800329:(1051,85,(1,5)),4909562:(1196,91,(2,2))}[seed]
    print('coverage',seed,sum(counts.values()),len(counts),len(front),counts[target],
          ranks,outcome(target,counts,front),'errors',
          sorted(fr.t.distance(target,x) for x in front),flush=True)


def run(archive,panel,callback):
    marker='            /* LAMBDA */'
    assert fr.OPTIONS.count(marker)==1
    seen=set()
    def collect(seed,j,ref,row,trace):
        assert seed not in seen
        callback(seed,extract(seed,j,ref,row,trace))
        seen.add(seed)
    with a.TemporaryDirectory() as tmp,a.patch.object(p,'audit',collect), \
         a.patch.object(p,'WRONG',WRONG),a.patch.object(
             fr,'OPTIONS',fr.OPTIONS.replace(marker,h.OBS+marker)):
        d=a.Path(tmp)
        fr.build(d/'probe')
        for case in panel:
            p.run(d,case,archive)
    assert len(seen)==len(panel)


def report(callback=evaluate):
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(a.Path,a.sys.argv[1:])
        archive,panel=choose(root,set(map(int,seen.read_text().split())))
        assert panel==FRESH
    assert len(KNOWN)==2
    run(archive,KNOWN+FRESH,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
