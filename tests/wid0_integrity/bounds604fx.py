# SPDX-License-Identifier: GPL-3.0-or-later
"""Necessary and sufficient gain scaling conditions for fixed word sets."""
from fractions import Fraction as Q
from dataclasses import dataclass
from terms604fw import u, f, terms, np


@dataclass(frozen=True)
class Constraint:
    fit: Q
    penalty: Q
    strict: bool
    source: tuple

    def passes(self,x):
        gap=self.fit-x*self.penalty
        return gap>0 if self.strict else gap>=0


def limits(rules):
    """Intersect affine half-lines for 0 < scale <= 1."""
    low,high=Q(0),Q(1)
    for r in rules:
        if r.penalty>0:
            high=min(high,r.fit/r.penalty)
        elif r.penalty<0:
            low=max(low,r.fit/r.penalty)
        elif not r.passes(Q(1)):
            return None
    def valid(x):
        return 0<x<=1 and all(r.passes(x) for r in rules)
    if low>high or not valid((low+high)/2):
        return None
    return low,valid(low),high,valid(high)


def constraints(seed,target,counts,parts,single):
    if target not in counts:
        raise ValueError('missing target')
    a,b=parts[target]
    rules=[]
    for w,n in counts.items():
        if w==target or (not single and n<counts[target]):
            continue
        if single and n>counts[target]:
            # No score can give the target sole dominance in this case.
            rules.append(Constraint(Q(0),Q(0),True,(seed,w)))
            continue
        x,y=parts[w]
        strict=(n==counts[target]) if single else (n>counts[target])
        rules.append(Constraint(Q(a)-Q(x),Q(b)-Q(y),strict,(seed,w)))
    return rules


def describe(bounds):
    if bounds is None:
        return 'empty'
    a,left,b,right=bounds
    return ('[' if left else '(')+f'{float(a):.10f}, {float(b):.10f}'+(']' if right else ')')


def check(seed,record):
    target,options,shared,corr,used=record
    sets,scores,_=u.data(seed,record)
    c=sets['union']
    parts={w:tuple(map(float,terms(w,corr,used).sum(axis=(1,2)))) for w in c}
    assert max(abs(a-b-scores[w]) for w,(a,b) in parts.items())<1e-8
    single=seed in (4802150,4902794,4905700)
    def valid(scale):
        values={w:scale*a-scale**2*b for w,(a,b) in parts.items()}
        front=f.frontier(c,values)
        return front=={target} if single else target in front
    rules=constraints(seed,target,c,parts,single)
    interval=limits(rules)
    # Compare the actual score sets, away from numeric ties, on both sides.
    points={Q(1),Q(1,2)}
    if interval:
        lo,_,hi,_=interval
        points.add((lo+hi)/2)
        for x in (lo,hi):
            points.update((x-Q(1,1000000),x+Q(1,1000000)))
    for x in points:
        if 0<x<=1:
            assert valid(float(x))==all(r.passes(x) for r in rules)
    print(seed,'zero',valid(0),'positive',describe(interval),'constraints',len(rules))
    for r in rules:
        if not r.penalty:
            continue
        x=r.fit/r.penalty
        if interval and x in interval[::2]:
            w=r.source[1]
            print('limit',f.fr.t.distance(w,target),'bits',c[target],c[w],
                  float(r.fit),float(r.penalty),r.strict)
    return rules,valid(0)


def report(replay=f.report):
    rules=[]
    zero=[]
    def collect(seed,record):
        rs,accept=check(seed,record)
        rules.extend(rs)
        zero.append(accept)
    replay(collect)
    assert len(zero)==6
    print('joint zero',all(zero),'positive',describe(limits(rules)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
