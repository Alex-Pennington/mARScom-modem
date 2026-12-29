"""Score every intact alternative through the tied third cost, with frozen 958 timing."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from context1006 import PINS, packed, records, render
from count941 import EDGES, best, histogram, metric
from sample958 import evaluate


def tied(v):
    costs = best(v)
    cutoff = costs[2]
    n = histogram(v,cutoff).total()
    assert n == 5 and costs[n-1] == cutoff < costs[n]
    live = [[(0,0)]]+[[] for _ in range(63)]
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = [[] for _ in range(64)]
        for s,b,t,x,y in EDGES:
            add = 2*(u*x+w*y)
            nxt[t].extend((d+add,p | (b << j)) for d,p in live[s])
        live = [sorted(row)[:n] for row in nxt]
    top = sorted(pair for row in live for pair in row)[:n]
    assert [d for d,p in top] == costs[:n]
    words = []
    for d,p in top:
        bits = [(p >> j)&1 for j in range(1920)]
        assert metric(bits,v) == d
        words.append(packed(bits))
    assert len(set(words)) == n
    return words


def run(root,d,cache):
    for key,truth,v,_ in records(cache):
        if not key.endswith('-intact'):
            continue
        raw = render(root,d,packed(truth),())
        assert sha256(raw).hexdigest()[:16] == PINS[key]
        words = tied(v[:3840].tolist())
        templates = [np.frombuffer(render(root,d,w,()),dtype='<i2').astype(float)
                     for w in words]
        try:
            k,gap,err = evaluate(np.frombuffer(raw,dtype='<i2').astype(float),templates,0)
        except AssertionError as exc:
            if exc.__traceback__.tb_next.tb_frame.f_code != evaluate.__code__:
                raise
            print(key,'window failure')
            continue
        errors = [sum((a^b).bit_count() for a,b in zip(w,packed(truth),strict=True))
                  for w in words]
        print(key,errors,k+1,gap,err,gap > 0 and errors[k] == 0)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),Path(sys.argv[2]))
