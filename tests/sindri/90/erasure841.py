"""Minimum distance to a single closed excursion under exact frame erasures."""
from collections import Counter
import sys

from check824 import read, unpack, air, require
from check685 import witness


def positions():
    return [[air((i//2)*8+i%2+2*k)//20 for k in range(4)] for i in range(180)]


def costs(frames,width,side):
    require(0<=width<=36 and side in ('head','tail'),'mask')
    return [sum(f>=width if side=='head' else f<36-width for f in group) for group in frames]


def analyze(path):
    frames = positions()
    records = read(path)
    require(len(records)==6 and len({r['pcm'] for r in records})==6,'native controls')
    for r in records:
        rows,_ = unpack(r['blocks'][7])
        require([j for group in frames for j in group]==[f-252 for _,_,f,*_ in rows],'native')
    for side in ('head','tail'):
        previous = 41
        for width in range(37):
            v = costs(frames,width,side)
            require(sum(v)==720-20*width,'conservation')
            distance,bits,flags = witness(v)
            require(0<=distance<=previous and sum(x for x,y in zip(v,flags) if y<0)==distance,'distance')
            if width in (0,36):
                require(distance==(40 if width==0 else 0),'anchor')
            if width in (0,6,12,18,24,30,36) or previous and not distance:
                print(side,width,sorted(Counter(v).items()),distance,bits)
            previous = distance


if __name__=='__main__':
    analyze(sys.argv[1])
