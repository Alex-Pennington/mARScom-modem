"""Verify interval selection independently. Grade decided bits, never claim delivery."""
import sys
from check687 import interval, combine, excursion, A, B, require, read, study
from trace688 import CASES


def verify(r):
    blocks = r['blocks']
    b = blocks[3]
    require(b['before_finish'] and not b['last'] and b['decided']==866 and
            b['width']==180 and (b['offset'],b['end'])==(67,90),'release')
    pairs = b['pairs']
    require(sorted(p for p,v in pairs)==list(range(720)),'mapping')
    cost,lo,hi,*delta = b['replay']
    err = {i for block in blocks for i in block['bits'] if i<866}
    require(len(set(delta))==len(delta) and all(506<=i<866 for i in delta),'causality')
    # The actual observer never reads err. Invert the analysis orientation
    # using the measured payload differences and the six-bit encoder carry.
    signs = [1-2*(sum(i-k in err for k in taps)%2)
             for i in range(540,720) for taps in (A,B)]
    seen = [(p,v*signs[2*(j//4)+j%2]) for j,(p,v) in enumerate(pairs)]
    require(sum(x<0 for x in combine(seen))==b['mismatches'],'native mismatch')
    require(interval([v for p,v in sorted(seen)])==(cost,lo,hi),'interval')
    act = hi-lo>=90
    require(act or not delta,'short action')
    alt = err.symmetric_difference(delta)
    region = set(range(536,720))
    return (lo,hi,int(act),excursion(combine(pairs)),
            excursion(combine(pairs,lo,hi) if act else combine(pairs)),
            len(err & region),len(alt & region),len(alt-region),len(set(delta)-region))


def check(path,cases=CASES,arms=study.PHASE):
    rows = read(path)
    roster = [(t,s,k) for t,s in cases for k in arms]
    require(len({r['pcm'] for r in rows})==len(roster),'inventory')
    for r,key in zip(rows,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==key,'identity')
        b = r['blocks'][3]
        print(r['seed'],r['label'],int(b['passed']),*verify(r),
              *[(int(r[k]['ok']),r[k]['overlap_bit_errors'],r[k]['sequence'],r[k]['n'])
                for k in ('stream','whole')])


if __name__=='__main__':
    check(sys.argv[1])
