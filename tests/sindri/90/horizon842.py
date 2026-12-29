"""Exact erasure-only ambiguity across two continuous 150S blocks."""
from erasure841 import positions, costs, require
from rival821 import encode
from check683 import branches

N = 180
DELAY = 34


def weights(width):
    f = positions()
    return costs(f,width,'tail')+costs(f,36-width,'head')+[4]*(2*DELAY)


def tie_sets(v):
    # Each state's bit mask is the union of input positions set on
    # any zero-cost path reaching that state. Project only one bit at a time.
    histories = {0:0}
    rolling = set()
    closed = None
    for t,(x,y) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = {}
        for s,h in histories.items():
            for bit in (0,1):
                d,a,b = branches(s,bit)
                if x*a+y*b==0:
                    nxt[d] = nxt.get(d,0) | h | (bit<<t)
        histories = nxt
        if t==N-1:
            closed = {i for i in range(N) if histories[0]>>i&1}
        if t>=DELAY and any(h>>(t-DELAY)&1 for h in histories.values()):
            rolling.add(t-DELAY)
    require(closed is not None and closed<=rolling,'horizon')
    return closed,rolling


def witnesses(v,delay):
    # Independent difference sequence. History bit 0 is most recent.
    # Require no surviving difference from start through the horizon.
    worlds = {0:0}
    out = {}
    for t in range(N+(delay or 0)):
        following = {}
        for s,union in worlds.items():
            for bit in (0,1):
                taps = 2*s+bit
                a = (taps&0x6d).bit_count()%2
                b = (taps&0x4f).bit_count()%2
                if a*v[2*t] or b*v[2*t+1]:
                    continue
                d = taps&63
                following[d] = following.get(d,0)|union|(bit<<t)
        worlds = following
        if delay is not None and t>=delay:
            out[t-delay] = any(h>>(t-delay)&1 for h in worlds.values())
    if delay is None:
        return {j for j in range(N) if worlds[0]>>j&1}
    return {j for j,b in out.items() if b}


def witness(v,i,closed):
    stop = N if closed else i+DELAY+1
    paths = {0:0}
    for t in range(stop):
        nxt = {}
        for s,h in paths.items():
            for bit in ((1,) if t==i else (0,1)):
                d,a,b = branches(s,bit)
                if not (a*v[2*t] or b*v[2*t+1]):
                    nxt.setdefault(d,h|(bit<<t))
        paths = nxt
    h = paths[0] if closed else min(paths.values())
    bits = [h>>j&1 for j in range(stop)]
    require(bits[i] and not any(a*b for a,b in zip(encode(bits),v[:2*stop],strict=True))
            and (not closed or not any(bits[-6:])),'witness')
    return [j for j,b in enumerate(bits) if b]


def check(width):
    v = weights(width)
    closed,rolling = tie_sets(v)
    require(closed==witnesses(v,None) and rolling==witnesses(v,DELAY),'order')
    for i in sorted(rolling):
        witness(v,i,i in closed)
    print(width,36-width,'closed',len(closed),'rolling',len(rolling),'additional',sorted(rolling-closed))
    if rolling-closed:
        i = min(rolling-closed)
        print('first',i,witness(v,i,False))


if __name__=='__main__':
    for w in range(37):
        check(w)
