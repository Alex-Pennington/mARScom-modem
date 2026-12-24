# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc WID 0 delivery attribution. Keep the complete parser output.
A label is never inserted in a candidate list or used to select a word.
"""
import os
from trace529 import run
from mix535 import (np, json, estimate, read, block, ROOT, BANDS, freeze, translate,
                    patch, unpack, word, decode, outcome, EPS, suffix532)
from rank535 import quadratic


def replay(seed,stock,edits):
    p = ROOT/str(seed)
    t,order,noise,sha,_ = json.loads((p/'receiver').read_text())
    env = dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    expected = unpack(stock[-1])
    for i,w in edits.items():
        assert (i+1)*40<=stock[3]
        env[f'PATCH530_{i}'] = str(w)
        env[f'VERIFY530_{i}'] = str(block(seed,i)[1][-1])
        expected[40*i:40*i+40] = decode(w)
    with patch.dict(os.environ,**env):
        digest,(_,_,[out]),logs = run(t,order,p/'audio',True,suffix532.dest/'probe')
    assert digest==sha and out[:5]==stock[:5]
    assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(edits)
    np.testing.assert_array_equal(unpack(out[-1]),expected)
    return out


def profile(seed,stock,i,r,band,delays,pair):
    p = ROOT/str(seed)
    meta,passes = block(seed,i)
    z,words = freeze(seed,i,r,band,pair)
    assert z.lag==r.delay
    banks = [np.fromfile(f).reshape(-1,2)[:,0].astype(int)
             for f in sorted(p.glob(f'bank.*.{i}'))]
    words = np.unique(np.concatenate([words]+banks))
    scores = np.hstack([quadratic(translate(z,band,r.frequency,d),words) for d in delays])
    picks = words[scores.argmax(0)]
    ref = unpack((p/'reference').read_text())
    truth = word(ref[i*40:i*40+40])
    ix = np.flatnonzero(words==truth)
    rank = 1+(scores>scores[ix.item()]+EPS).sum(0) if len(ix) else None
    errors = lambda ws: [int(w^truth).bit_count() for w in ws]
    print(seed,i,'quality',round(meta[5],6),'alt',int(meta[6]),'errors',errors(passes),
          'bank membership',[int(truth in x) for x in banks],len(words),'nearest',min(errors(words)),
          'ranks',rank,'winner errors',errors(picks),flush=True)
    return int(picks[1])


def inspect(seed=5350501):
    p = ROOT/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    r = read(seed)
    fits = estimate(r)
    band,d = fits[-1][:2]
    assert all(t[:2]==(band,d) for t in fits) and d==r.delay==-10
    delays = sorted({t[2] for t in fits})
    print(seed,'delays',delays,flush=True)
    picks = {i:profile(seed,stock,i,r,BANDS[band],delays,(-10,-9)) for i in (4,5)}
    ref = (p/'reference').read_text()
    for label,edits in [('refined',{4:block(seed,4)[1][1]}),('four',{4:picks[4]}),
                        ('five',{5:picks[5]}),('both',picks)]:
        out = replay(seed,stock,edits)
        print(seed,label,out[3],outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    inspect()
