"""Independent fixed-boundary count via unpruned 45-step prefix/suffix sums."""
import sys
import numpy as np

from list805 import A, B, require, histogram, vectors


def split(u):
    # Each half has at most 2**45 histories. Convert to Python integers
    # before multiplying counts across halves.
    def walk(reverse):
        data = np.zeros((64,1),dtype=np.int64)
        data[0,0] = 1
        width = 0
        for j in (range(89,44,-1) if reverse else range(45)):
            x,y = u[2*j:2*j+2]
            pad = abs(x)+abs(y)
            out = np.zeros((64,data.shape[1]+2*pad),dtype=np.int64)
            for v in range(128):
                src,dst = v>>1,v&63
                if reverse:
                    src,dst = dst,src
                off = pad+x*(sum(v>>k&1 for k in A)%2)+y*(sum(v>>k&1 for k in B)%2)
                out[dst,off:off+data.shape[1]] += data[src]
            width += pad
            data = out
        require(data.sum()==1<<45,'half count')
        return data,width
    left,l = walk(False)
    right,r = walk(True)
    less = ties = 0
    for a,b in zip(left,right,strict=True):
        cum = b.cumsum()
        for j in np.flatnonzero(a):
            k = l+r-int(j)
            if k>0:
                less += int(a[j])*int(cum[min(k,len(b))-1])
            if 0<=k<len(b):
                ties += int(a[j])*int(b[k])
    return less,ties


if __name__=='__main__':
    for row,u in vectors(*sys.argv[1:]):
        h = histogram(u)
        counts = split(u)
        require(counts==(h.total()-h[0],h[0]), 'split count')
        print(row['seed'],*counts)
