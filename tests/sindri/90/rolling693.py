"""Exploratory shortest-tie replay on overlapping observations, no receiver writes."""
from itertools import chain
import sys
from ties693 import optima
from check690 import combine, decode, changes, inspect, rows, fresh, require
from check692 import rows as noisy


def compare(r):
    u,native,ref,pairs = inspect(r)
    out = []
    for length in (720,1440):
        ps = pairs[:length]
        _,hits = optima(ps)
        a,z = min(hits,key=lambda x:(x[1]-x[0],x))
        if z-a<90:
            out.append((a,z,0,0))
            continue
        before = decode(u[:1080+length//2])
        updated = [(p,-x if a<=p<z else x) for p,x in pairs]
        after = decode(u[:1080]+combine(updated[:length]))
        delta = changes(before,after)
        # Record 2 starts at 360. Record 3 starts at 536.
        start = 360 if length==720 else 536
        prior = sum(i<start for i in delta)
        out.append((a,z,len(delta),prior))
        if delta and not prior:
            pairs = updated
            u = u[:1080]+combine(pairs)
    replay = decode(u)
    require(len(replay)==len(native)==len(ref),'coverage')
    mistakes = changes(replay,ref)
    return out,len(mistakes),len(mistakes-changes(native,ref))


if __name__=='__main__':
    a,b,c = sys.argv[1:]
    for r in chain(rows(a),fresh(b),noisy(c)):
        print(r['seed'],r['label'],*compare(r))
