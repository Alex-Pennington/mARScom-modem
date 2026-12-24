# SPDX-License-Identifier: GPL-3.0-or-later
"""Research only. Guarded prediction with two gain time scales.
Keep acquisition, prior decisions, pending state and native EOM checks.
Do not release on a partial or contested prefix/suffix.
"""
from rank535 import (np, estimate, read, CASES, PAIRS, CACHE, ROOT, Path, json, patch,
                     EPS, block, freeze, score, translate, BANDS, word, unpack)
from trace529 import marker
from gate530 import decode, outcome
import suffix532


def combine(v):
    # Average normalized predictive losses, not fitted gains. Require
    # independent agreement of the whole-block predictor and the fit.
    return np.hstack((v[:,:3], v[:,6:9], v[:,12:15],
                      .5*(v[:,3:6]+v[:,6:9]), .5*(v[:,9:12]+v[:,12:15])))


def lead(words,v):
    k = v[:,1].argmax()
    gap = (v[k]-np.delete(v,k,axis=0).max(0)).min()
    return int(words[k]),float(gap),bool(v[k].min()>0 and gap>EPS)


def probe(seed,stock,edits):
    # Cache diagnostic trace separately per edit pattern. Reject cache reuse
    # when the audio digest or a word differs (suffix532.inspect).
    path = Path('mix535')/('_'.join(map(str,sorted(edits))))
    path.mkdir(mode=0o700,parents=True,exist_ok=True)
    exe = path/'probe'
    if not exe.exists():
        exe.symlink_to((suffix532.dest/'probe').resolve())
    opts = {j:(block(seed,j)[1][2],w,True,3) for j,w in edits.items()}
    with patch.object(suffix532,'dest',path):
        out,diffs = suffix532.inspect(seed,opts)
    if not out[2]:
        return out,'no EOM'
    end = out[3]
    if end < 40*(max(edits)+1) or end != 4*len(out[-1]):
        return out,'partial'
    bits = []
    for j in range(out[4]):
        raw = np.fromfile(path/str(seed)/f'resume.{j}',count=127)
        passes = tuple(map(word,raw[7:].astype(int).reshape(3,40)))
        if j<=stock[4]:
            assert passes==block(seed,j)[1]
        bits.extend(decode(edits.get(j,passes[2])))
    np.testing.assert_array_equal(bits[:end],unpack(out[-1]))
    np.testing.assert_array_equal(bits[end:end+len(marker)],marker)
    if diffs or out[6]:
        return out,('disagreement', [d[0] for d in diffs],out[6])
    return out,'clean'


def entry(seed,stock):
    i = stock[4]
    if stock[2] or not all(stock[:2]) or i<1 or stock[3]!=-1 or stock[6]:
        return 'stock'
    p = ROOT/str(seed)
    if len(stock[-1])!=10*i or not (p/f'stock.{i}').exists():
        return 'no stop'
    meta,base = block(seed,i)
    if meta[5]>=.25 or not (base[0]!=base[1]==base[2]):
        return 'pass'
    if any(len(set(block(seed,j)[1]))!=1 for j in range(i)):
        return 'prefix'
    r = read(seed)
    if not r.delay or r.delay!=meta[1]:
        return 'no lag'
    fits = estimate(r)
    band,d,_,_,_ = fits[-1]
    if not band or any(t[:2]!=(band,d) for t in fits) or min(t[3] for t in fits[:4])<=0:
        return 'preamble'
    if abs(d-r.delay)>1:
        return 'spacing'
    # Resolve the second endpoint without payload scores.
    other = r.delay if r.delay!=d else d+(-1 if np.mean([t[2] for t in fits])<=d else 1)
    pair = tuple(sorted((d,other)))
    ds = sorted({float(np.clip(t[2],*pair)) for t in fits}|{float(d)})
    return r,BANDS[band],pair,ds


def evaluate(seed,stock,archive=False):
    spec = entry(seed,stock)
    if isinstance(spec,str):
        return stock,spec
    r,band,pair,ds = spec
    i = stock[4]
    z,words = freeze(seed,i,r,band,pair)
    accepted = []
    for lag in ds:
        if archive:
            data = np.load(CACHE/f'{seed}_{i}_{lag:.2f}.npz')
            np.testing.assert_array_equal(words,data['words'])
            v = data['scores']
        else:
            v = score(translate(z,band,r.frequency,lag),words)
        pick,gap,ok = lead(words,combine(v))
        print(seed,i,lag,len(words),'margin',round(1000*gap,5),'pass',ok,flush=True)
        if not ok or pick in block(seed,i)[1]:
            return stock,'rank'
        accepted.append(pick)
    if len(set(accepted))!=1:
        return stock,'delay split'
    out,reason = probe(seed,stock,{i:accepted[0]})
    return (out if reason=='clean' else stock),reason


def trial(seed,archive=False):
    p = ROOT/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    out,reason = evaluate(seed,stock,archive)
    ref = (p/'reference').read_text()
    before,after = [outcome(x,ref,t[8])[0] for x in (stock,out)]
    print(seed,t[8],reason,before,after,out[3],flush=True)
    return before,after


def counterfactual(seed):
    p = ROOT/str(seed)
    stock = json.loads((p/'receiver').read_text())[4][0]
    i = stock[4]
    lag = estimate(read(seed))[-1][2]
    edits = {}
    for j in ([i,i-1] if seed==5320602 else [i]):
        a = np.load(CACHE/f'{seed}_{j}_{lag:.2f}.npz')
        w,gap,ok = lead(a['words'],combine(a['scores']))
        edits[j] = w
        out,reason = probe(seed,stock,edits)
        label,errors = outcome(out,(p/'reference').read_text(),'dual')
        print('diagnostic',seed,j,lag,ok,round(1000*gap,4),out[3],reason,label,
              [(k,n) for k,n in enumerate(errors) if n],flush=True)


if __name__=='__main__':
    for seed in CASES:
        trial(seed,True)
    for seed in (5330304,5310204,5320602,5320606):
        counterfactual(seed)
