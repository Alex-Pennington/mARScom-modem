"""Exact cost envelope of a fixed rival under disagreement scaling."""
from fractions import Fraction
import sys

from shape798 import changed, cohort, require, witness
from check685 import limit


def bounds(groups):
    # Sign disagreement is independent of orientation. Apply one common
    # continuous nonnegative scale only on these positions before clipping.
    a = [sum(r) if min(r)<0<max(r) else 0 for r in groups]
    b = [0 if min(r)<0<max(r) else limit(sum(r),127) for r in groups]
    stock = [limit(t,127)+u for t,u in zip(a,b,strict=True)]
    require(stock==[limit(sum(row),127) for row in groups], 'stock')
    cost,bits,_ = witness(stock)
    positions = changed(bits)
    knots = {Fraction(0),Fraction(1)}
    knots.update(Fraction(127,abs(a[j])) for j in positions if a[j])
    values = {k:sum(limit(a[j]*k,127)+b[j] for j in positions) for k in knots}
    require(values[1]==cost, 'cost')
    return cost, max(v for k,v in values.items() if k<=1), max(values.values()), witness(b)[0]


def check(path):
    rows = list(map(bounds,cohort(path)))
    for i,row in enumerate(rows):
        print(i,*row)
    require([i for i,r in enumerate(rows) if r[1]<0]==[0,1,2,4,5,6,8,9], 'attenuation')
    require([i for i,r in enumerate(rows) if r[2]<0]==[0,5,6], 'all scales')
    require([r[3] for r in rows[10:]]==[0,-64,-295], 'controls')


if __name__=='__main__':
    check(sys.argv[1])
