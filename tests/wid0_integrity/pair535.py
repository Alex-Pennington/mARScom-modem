# SPDX-License-Identifier: GPL-3.0-or-later
"""All-or-nothing adjacent-pair diagnostic at the native integer delay.
Compare the full competition with every original pass and logged bank.
Preserve all bits outside two contested complete interior payload words.
"""
from adjacent535 import (ROOT, block, replay, estimate, read, BANDS, np, word,
                         unpack, json, outcome)
from mix535 import combine, lead, score
from template533 import shape, project, map529


def decide(seed,stock):
    if not all(stock[:3]) or stock[6]!=1 or stock[3]!=4*len(stock[-1]):
        return stock,'stock'
    n = stock[3]//40
    passes = [block(seed,i)[1] for i in range(stock[4])]
    contested = [j for j,row in enumerate(passes) if len(set(row))>1]
    if len(contested)!=2 or contested[0]<1 or contested[1]!=contested[0]+1 or contested[1]+1>=n:
        return stock,'geometry'
    if sum(passes[i][1]!=passes[i][2] for i in contested)!=1:
        return stock,'no override'
    if not all(block(seed,i)[0][1] for i in contested):
        return stock,'no lag'
    r = read(seed)
    fits = estimate(r)
    b,d = fits[-1][:2]
    if not b or any(a[:2]!=(b,d) or a[3]<=0 for a in fits[:4]) or abs(d-r.delay)>1:
        return stock,'preamble'
    edits = {}
    for i in contested:
        z = map529.grid(seed,'stock',i)
        assert z.lag==r.delay!=0
        matched = shape(z,BANDS[b],r.frequency,r.delay)
        pools = [project(g,j)[0] for g in (z,matched) for j in range(3)]
        banks = [np.fromfile(f).reshape(-1,2)[:,0].astype(int)
                 for f in sorted((ROOT/str(seed)).glob(f'bank.*.{i}'))]
        words = np.unique(np.concatenate(pools+banks+[np.array(passes[i])]))
        vals = score(matched,words)
        pick,gap,ok = lead(words,combine(vals))
        print(seed,i,len(words),'min per thousand',round(1000*gap,5),
              'unanimous',ok,'preserve',pick==passes[i][2],flush=True)
        if not ok:
            return stock,'rank'
        if pick!=passes[i][2]:
            edits[i] = pick
    if not edits:
        return stock,'confirmed'
    return replay(seed,stock,edits),sorted(edits)


def trial(seed):
    p = ROOT/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    out,reason = decide(seed,stock)
    ref = (p/'reference').read_text()
    before,after = [outcome(x,ref,t[8]) for x in (stock,out)]
    print(seed,t[8],reason,before,after,out[3],flush=True)
    return before,after


if __name__=='__main__':
    for s in (5350501,4700784,4710436,4700202,5311204,5333201,4806902,5270602):
        trial(s)
