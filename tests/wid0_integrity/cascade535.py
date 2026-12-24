# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc second-stop attribution, never part of hold535.
Reuse the first resumed trace, keep all intervening words and test for
natural completion after a second independently ranked weak stop.
"""
import os
from trace529 import run
from mix535 import (np, json, block, ROOT, patch, Path, unpack, decode, marker, word,
                    suffix532, outcome, entry, freeze, translate, score, combine, lead)
import map529
import rank535


def audit(center_only=False):
    s = 5350502
    p = ROOT/str(s)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    r,band,pair,ds = entry(s,stock)
    parent = Path('mix535/1')
    path = parent/str(s)
    digest,opts,partial = json.loads((path/'validated').read_text())
    assert digest==sha and not partial[2] and not partial[6]
    i,j = stock[4],partial[4]
    assert (i,j)==(1,5)
    def original(k):
        v = np.fromfile(path/f'resume.{k}',count=127)
        assert v[0]==k
        return v[:7],tuple(map(word,v[7:].astype(int).reshape(3,40)))
    first = opts[str(i)][1]
    bits = []
    for k in range(j):
        _,passes = original(k)
        assert k==i or len(set(passes))==1
        bits.extend(decode(first if k==i else passes[2]))
    np.testing.assert_array_equal(bits,unpack(partial[-1]))
    h,base = original(j)
    assert h[1]==r.delay and h[5]<.25 and base[0]!=base[1]==base[2]
    grid = map529.grid
    with patch.object(rank535,'block',lambda seed,k:original(k)),patch.object(map529,'root',parent), \
         patch.object(map529,'grid',lambda seed,name,k:grid(seed,'resume',k)):
        z,words = freeze(s,j,r,band,pair)
    leaders = []
    for d in ds:
        model = translate(z,band,r.frequency,d)
        if center_only:
            # Post-hoc sensitivity only. Refit just the center column,
            # with no admission claim and no use of labels.
            model.y = model.y[[1]]
            values = rank535.quadratic(model,words)[:,0]
            leaders.append((int(words[values.argmax()]),True))
            continue
        a = score(model,words)
        pick,gap,ok = lead(words,combine(a))
        print(s,j,d,len(words),round(1000*gap,5),ok,'in passes',pick in base,flush=True)
        leaders.append((pick,ok))
    ref = (p/'reference').read_text()
    truth = word(unpack(ref)[j*40:j*40+40])
    print('first errors',int(first^word(unpack(ref)[40:80])).bit_count(),'second errors',
          [int(w^truth).bit_count() for w in base+tuple(w for w,_ in leaders)],flush=True)
    if len(set(leaders))!=1 or not leaders[0][1] or leaders[0][0] in base:
        return
    edits = {i:first,j:leaders[0][0]}
    dest = Path('cascade535')
    dest.mkdir(mode=0o700,exist_ok=True)
    env = dict(PAYLOAD524=str(s),NOISE526=str(noise),SHIFT524='0',TRACE529=str(dest/'resume'))
    for k,w in edits.items():
        env[f'PATCH530_{k}'] = str(w)
        env[f'VERIFY530_{k}'] = str(original(k)[1][2])
        env[f'WEAK532_{k}'] = '1'
    with patch.dict(os.environ,**env):
        digest,(_,_,[out]),logs = run(t,order,p/'audio',True,suffix532.dest/'probe')
    assert digest==sha and out[:2]==stock[:2]
    assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==[i,j]
    bits,diffs = [],[]
    for k in range(out[4]):
        raw = np.fromfile(dest/f'resume.{k}',count=127)
        passes = tuple(map(word,raw[7:].astype(int).reshape(3,40)))
        if k<=j:
            assert passes==original(k)[1]
        if k not in edits and len(set(passes))!=1:
            diffs.append(k)
        bits.extend(decode(edits.get(k,passes[2])))
    if out[2]:
        end = out[3]
        assert end==4*len(out[-1]) and end>=40*(j+1)
        np.testing.assert_array_equal(bits[:end],unpack(out[-1]))
        np.testing.assert_array_equal(bits[end:end+len(marker)],marker)
    print('two-stop intervention',out[:7],diffs,outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    import sys
    assert sys.argv[1:] in ([],['center'])
    audit(bool(sys.argv[1:]))
