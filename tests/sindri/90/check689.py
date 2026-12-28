"""Check the frozen 688 observer against a separate finite-path decoder."""
import sys
from check683 import branches, read, require
from check687 import combine, interval, study
from check688 import verify
from shift689 import CASES

EDGES = [(s,*branches(s,b),b) for s in range(64) for b in (0,1)]


def decode(u):
    # Accumulate cost without renormalization. First predecessor wins ties.
    # Keep the survivor as bits rather than walking the native history table.
    inf = 10**9
    scores = [0]+[inf]*63
    words = [0]*64
    output = []
    for i in range(0,len(u),2):
        a,b = u[i:i+2]
        nxt,paths = [inf]*64,[0]*64
        for s,t,x,y,bit in EDGES:
            if scores[s]==inf:
                continue
            c = scores[s]+a*x+b*y
            if c<nxt[t]:
                nxt[t] = c
                paths[t] = ((words[s]<<1)|bit)&((1<<35)-1)
        scores,words = nxt,paths
        if i>=68:
            output.append(words[scores.index(min(scores))]>>34)
    return output


def encoded(bits):
    out = []
    state = 0
    for bit in bits:
        state,x,y = branches(state,bit)
        out.extend((1-2*x,1-2*y)*2)
    return out


def changes(x,y):
    return {j for j,(a,b) in enumerate(zip(x,y,strict=True)) if a!=b}


def inspect(r):
    b = r['blocks'][3]
    verify(r)
    u = b['history']
    native = decode(u)
    require(len(native)==866,'decisions')
    errors = {i for z in r['blocks'] for i in z['bits'] if i<866}
    ref = [x^(j in errors) for j,x in enumerate(native)]
    align = encoded(ref)[2160:2880]
    pairs = [(p,x*s) for (p,x),s in zip(b['pairs'],align,strict=True)]
    after = [(720+p,b['next'][p]) for p,_ in pairs]
    require(combine(pairs)+combine(after)==u[1080:],'input identity')
    signs = encoded(native)[2160:]
    oriented = sorted((p,x*s) for (p,x),s in zip(pairs,signs[:720],strict=True))
    score,lo,hi,*delta = b['replay']
    require(interval([v for p,v in oriented])==(score,lo,hi),'selector')
    active = hi-lo>=90
    alt = decode(u[:1080]+combine(pairs,lo,hi)+u[1440:]) if active else native
    require(changes(native,alt)==set(delta),'native shadow')
    return u,native,ref,pairs+after


def rows(path):
    data = read(path)
    roster = [(t,s,k) for t,s in CASES for k in study.PHASE]
    require(len({r['pcm'] for r in data})==len(roster),'inventory')
    for r,key in zip(data,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==key,'roster')
        yield r


def counts(bits):
    return tuple(sum(a<=i<b for i in bits) for a,b in [(0,536),(536,720),(720,866)])


if __name__=='__main__':
    for r in rows(sys.argv[1]):
        u,native,ref,_ = inspect(r)
        b = r['blocks'][3]
        _,lo,hi,*delta = b['replay']
        before = changes(native,ref)
        print(r['seed'],r['label'],int(b['passed']),lo,hi,int(hi-lo>=90),
              counts(before),counts(before^set(delta)),len(set(delta)-set(range(536,720))),
              *[(int(r[k]['ok']),r[k]['overlap_bit_errors'],r[k]['sequence'],r[k]['n'])
                for k in ('stream','whole')])
