# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact scale intervals for fixed agreement words, with independent frontier checks."""
from bounds604fx import Q,constraints,limits,describe,terms
from merge604gx import counts,h,np,gt,aq,Path,TemporaryDirectory,report,PANEL

ARMS=('original','selected','shifted')
FRAMES=('native','flat')


def lists(a):
    base,selected,shifted=a.transpose(2,0,1)
    for views in ([base],[base,selected],[base,shifted]):
        yield counts(views)


def fits(c,z,used):
    parts={}
    for w in c:
        fit,pen=map(float,terms(w,z,used).sum(axis=(1,2)))
        assert abs(fit-pen-h.score(w,z,used).sum())<1e-8
        parts[w]=(Q(fit),Q(pen))
    return parts


def contains(interval,x):
    if not interval:
        return False
    a,left,b,right=interval
    return (a<x or (a==x and left)) and (x<b or (x==b and right))


def regions(parts,c):
    # Membership can change only at an endpoint of some word's interval.
    live={w:limits(constraints(0,w,c,parts,False)) for w in c}
    events=sorted({Q(0),Q(1)}|{x for pair in live.values() if pair for x in pair[::2]})
    for a,b in zip(events,events[1:]):
        for x in ((a+b)/2,b):
            active={w for w,pair in live.items() if contains(pair,x)}
            scores={w:f-x*p for w,(f,p) in parts.items()}
            # Separate exact calculation, grouping by support without root tests.
            direct=set()
            best=None
            for n in sorted(set(c.values()),reverse=True):
                words=[w for w in c if c[w]==n]
                peak=max(scores[w] for w in words)
                if best is None or peak>best:
                    direct.update(w for w in words if scores[w]==peak)
                    best=peak
            assert active==direct and active
            yield x,active


def screen(target,c,parts,single,original):
    rules=constraints(0,target,c,parts,single)
    interval=limits(rules)
    novel=set()
    wrong_single=set()
    sizes=[]
    valid=False
    safe=False
    for x,front in regions(parts,c):
        passes=front=={target} if single else target in front
        assert passes==contains(interval,x)
        valid|=passes
        new=front-original-{target}
        novel.update(new)
        safe|=passes and not new
        if len(front)==1 and target not in front:
            wrong_single.update(front)
        sizes.append(len(front))
    assert valid==(interval is not None)
    return interval,rules,novel,wrong_single,(min(sizes),max(sizes)),safe


def distance(t,w):
    return (int(t,16)^int(w,16)).bit_count()


def evaluate(seed,r,a):
    t,_,_,corr,used,raw=r
    panels=list(lists(a))
    joint=set(panels[0])-{t}
    for frame,z in zip(FRAMES,[corr,raw]):
        parts=fits(set().union(*panels),z,used)
        original=aq.compare(t,panels[0],{w:float(h.score(w,z,used).sum()) for w in panels[0]})[0]
        assert original=={w for w in panels[0] if contains(limits(
            constraints(seed,w,panels[0],parts,False)),Q(1))}
        single=original=={t}
        assert single==(seed!=4801458)
        for name,c in zip(ARMS,panels):
            interval,rules,new,bad,sizes,safe=screen(t,c,parts,single,original)
            print(seed,frame,name,'rules',len(rules),'scale',describe(interval),
                  'sizes',sizes,'new distinct wrong',len(new),'wrong singleton',len(bad),
                  'any pass without new wrong',safe)
            blockers={rule.source[1]:rule for rule in rules if limits([rule]) is None}
            joint.intersection_update(blockers)
            for w,rule in blockers.items():
                print('blocker',distance(t,w),'bits, support',c[t],c[w],
                      'delta',round(float(rule.fit),6),round(float(rule.penalty),6))
    print(seed,'same blockers across six lists',sorted(distance(t,w) for w in joint))
    return joint


def replay(callback):
    with TemporaryDirectory() as work:
        exe=Path(work)/'closed'
        aq.build(exe)
        report(lambda seed,r:callback(seed,r,gt.evaluate(seed,r,exe)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    replay(evaluate)
