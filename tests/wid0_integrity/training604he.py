# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate exact training from forced proposal membership on the 604hd inputs."""
from spectral604hd import FRESH,fresh,score,decision,distance,h,np
from teacher604gd import rake,closed,edits,decode
from margin604go import other,check

EPS=1e-8


def path(target,soft):
    bits=np.roll(np.unpackbits(np.frombuffer(bytes.fromhex(target),dtype=np.uint8)),-6)
    own,rival=other(bits,soft[np.arange(80)*11%80].reshape(40,2))
    winner=np.packbits(closed(soft)).tobytes().hex()
    assert abs(own-check(target,soft))<EPS
    assert abs(max(own,rival)-check(winner,soft))<EPS
    delta=own-rival
    if abs(delta)>EPS:
        assert (delta>0)==(winner==target)
    return winner,delta


def compare(target,scores):
    if target not in scores or decision({target:scores[target]})!=target:
        raise ValueError('missing reference')
    lead=decision(scores)
    rivals=[s for w,s in scores.items() if w!=target]
    if not rivals:
        return 1,None,0
    gap=scores[target]-max(rivals)
    assert (gap>EPS)==(lead==target)
    rank=1+sum(x>scores[target]+EPS for x in rivals)
    return rank,round(gap,6),None if lead is None else distance(target,lead)


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    nearest=min(options,key=lambda r:(distance(target,r[0]),r[0]))
    panel=options[::384]+[nearest]
    assert len(options)==1536 and len(panel)==5
    words=set(shared)|{target}
    successes=[]
    for j,z in enumerate((corr,raw),1):
        for row in panel:
            assert decode(row[0],z,used)==row[j]
        def gap(w):
            return path(target,rake(z,used,h.labels(w)))
        base,margin=gap(target)
        _,near=gap(nearest[0])
        left=[gap(w)[1] for w in edits(target)]
        wins={i for i,d in enumerate(left) if d>EPS}
        successes.append(wins)
        results=[compare(target,d) for d in score(words,z,used)]
        print(seed,'native' if j==1 else 'flat','near errors and margin',
              distance(target,nearest[j]),round(near,6),'exact errors and margin',
              distance(target,base),round(margin,6),'edits wins ties range',len(wins),
              sum(abs(d)<=EPS for d in left),round(min(left),6),round(max(left),6),
              'added',target not in shared,'base power',results,flush=True)
    print('same edit wins',len(set.intersection(*successes)),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fresh(evaluate)
