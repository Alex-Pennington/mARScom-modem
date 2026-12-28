"""Sequential shadow replay. No transmitted data or stock verdict selects intervals."""
import sys
from ties693 import optima
from check689 import changes, combine, decode, read, require
from windows694 import CASES, study

EOM = bytes((0xd2,0xa6,0xa5,0x4d))
PATTERN = bytes((v>>j)&1 for v in EOM for j in range(8))


def marker(bits):
    return bytes(bits[:len(bits)//8*8]).find(PATTERN)


def window(left,right,p):
    return list(zip(p,left,strict=True))+[(i+720,x) for i,x in zip(p,right,strict=True)]


def replay(soft,p):
    require(sorted(p)==list(range(720)) and len(soft)==12 and
            all(len(s)==720 for s in soft),'dimensions')
    raw = [s[:] for s in soft]
    state = []
    actions = []
    emitted = []
    for i in range(11):
        if not i:
            state.extend(combine(list(zip(p,raw[0],strict=True))))
        state.extend(combine(list(zip(p,raw[i+1],strict=True))))
        bits = decode(state)
        require(bits[:len(emitted)]==emitted,'changed committed bits')
        if marker(bits)>=0:
            return bits,actions,marker(bits)
        if i==10:
            break
        pairs = window(raw[i],raw[i+1],p)
        cost,hits = optima(pairs)
        lo,hi = min(hits,key=lambda x:(x[1]-x[0],x))
        if hi-lo>=90:
            edited = [(j,-x if lo<=j<hi else x) for j,x in pairs]
            trial = state[:-720]+combine(edited)
            alt = decode(trial)
            delta = changes(bits,alt)
            prior = sum(j<len(emitted) for j in delta)
            actions.append((i,lo,hi,cost,len(delta),prior))
            if delta and not prior:
                state,bits = trial,alt
                raw[i] = [x for j,x in edited[:720]]
                raw[i+1] = [x for j,x in edited[720:]]
                if marker(bits)>=0:
                    return bits,actions,marker(bits)
        emitted = bits[:8*((i+1)*180//8)]
    return bits,actions,marker(bits)


def check(r):
    blocks = r['blocks']
    b = blocks[-1]
    p,soft = b['positions'],b['soft']
    baseline = decode([v for s in soft for v in combine(list(zip(p,s,strict=True)))])
    require(baseline==b['native'] and marker(baseline)==b['marker']==1920,'stock')
    alt,actions,end = replay(soft,p)
    # Only now compare with reference data via native byte differences.
    errors = {j for z in blocks for j in z['bits']}
    require(len(errors)==r['stream']['overlap_bit_errors'],'stock payload')
    require(len(alt)>=1920 and end==1920,'marker shift')
    delta = changes(baseline[:1920],alt[:1920])
    after = errors^delta
    early = [j for j,z in enumerate(blocks) if z['passed'] and
             any(z['offset']*8<=i<z['end']*8 for i in after)]
    return actions,len(errors),len(after),len(after-errors),early,end


def rows(path):
    data = read(path)
    roster = [(t,s,k) for t,s in CASES for k in study.PHASE]
    require(len({r['pcm'] for r in data})==len(roster),'inventory')
    for r,key in zip(data,roster,strict=True):
        require((r['task'],r['seed'],r['label'])==key,'roster')
        yield r


if __name__=='__main__':
    for r in rows(sys.argv[1]):
        print(r['seed'],r['label'],*check(r),r['stream']['ok'],r['whole']['ok'],
              r['whole']['overlap_bit_errors'],flush=True)
