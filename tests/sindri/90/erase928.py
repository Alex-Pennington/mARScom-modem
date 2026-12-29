"""Challenge one contribution at a time on the selected closed wrong prefix."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from agree922 import load
from metric916 import build, encode, replay
from prefix918 import trace


def run(exe,cache):
    truth,v = load(cache/'9240101-noise')
    rolling,log = trace(truth,v,targets=(653,656))
    cost,_,ties,bad = log[1919]
    assert (cost,ties,bad)==(-98,1,(645,647,649,653,656))
    rival = [b^(j in bad) for j,b in enumerate(truth)]
    terms = {j:2*(y-x)*v[j] for j,(x,y) in
             enumerate(zip(encode(truth),encode(rival),strict=True)) if x!=y}
    assert sum(terms.values())==cost and all(1260<=j<1440 for j in terms)
    print('local differences',[(j-1260,t) for j,t in terms.items()])
    indices = [j for j,t in terms.items() if t<0]
    for name in ('9240101-noise','9240101-intact','9240102-noise','9240102-intact'):
        ref,values = load(cache/name)
        rows = []
        for j in indices:
            edited = list(values)
            edited[j] = 0
            rows.append(edited)
        for j,row,msb in zip(indices,rows,replay(exe,ref,rows),strict=True):
            errors,history = trace(ref,row,targets=(653,656))
            assert errors == msb
            best,_,n,full = history[1919]
            print(name,j-1260,'emitted',sorted(i^7 for i in errors),'full',best,n,full)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(),Path(tmp)),Path(sys.argv[2]))
