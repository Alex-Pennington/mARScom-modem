"""Select a joint interval with only the signed evidence available at release."""
import sys
from check689 import (changes, combine, counts, decode, encoded, inspect,
                      interval, read, require, rows, study)
from joint690 import CASES


def replay(u,pairs):
    require(len(u)==1800 and len(pairs)==1440 and
            sorted(p for p,x in pairs)==list(range(1440)),'history')
    require(combine(pairs)==u[1080:],'input')
    native = decode(u)
    align = encoded(native)[2160:]
    require(len(align)==1304,'decided span')
    # 34 undecided bits give 136 missing soft positions. Never decode
    # beyond the release point or invent signs to fill their places.
    evidence = [0]*1440
    for (p,x),s in zip(pairs[:len(align)],align,strict=True):
        evidence[p] = s*x
    cost,lo,hi = interval(evidence)
    alt = native
    if hi-lo>=90:
        alt = decode(u[:1080]+combine(pairs,lo,hi))
    return native,alt,lo,hi,cost


def fresh(path):
    data = read(path)
    roster = [(t,s,k) for t,s in CASES for k in study.PHASE]
    require(len({r['pcm'] for r in data})==len(roster),'inventory')
    for r,key in zip(data,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==key,'roster')
        yield r


def check(r):
    b = r['blocks'][3]
    if 'raw' in b:
        # Use positions only from the interleaver permutation. Source
        # both sign and magnitude directly from the demapper.
        pairs = [(p,b['raw'][p]) for p,_ in b['pairs']]
        pairs += [(p+720,b['next'][p]) for p,_ in b['pairs']]
        native,alt,lo,hi,cost = replay(b['history'],pairs)
        _,orig,ref,restored = inspect(r)
        require(orig==native and pairs==restored,'raw comparison')
    else:
        # 689 stored block 3 in reference orientation. Restore and
        # cross-check the unmodified native shadow before analysis.
        u,orig,ref,pairs = inspect(r)
        native,alt,lo,hi,cost = replay(u,pairs)
        require(orig==native,'baseline')
    before,after = changes(native,ref),changes(alt,ref)
    # Separate post-hoc check, never fed to replay().
    truth = [0]*1440
    for (p,x),sign in zip(pairs[:1304],encoded(ref)[2160:],strict=True):
        truth[p] = x*sign
    _,a,z = interval(truth)
    oracle = decode(b['history'][:1080]+combine(pairs,a,z)) if z-a>=90 else native
    return lo,hi,cost,counts(before),counts(after),counts(changes(native,alt)),(a,z,len(changes(oracle,ref)))


if __name__=='__main__':
    for path in sys.argv[1:]:
        group = fresh if 'raw' in read(path)[0]['blocks'][3] else rows
        for r in group(path):
            *result,reference = check(r)
            print(r['seed'],r['label'],int(r['blocks'][3]['passed']),*result,
                  *[(int(r[k]['ok']),r[k]['overlap_bit_errors'],r[k]['sequence'],r[k]['n'])
                    for k in ('stream','whole')],reference)
