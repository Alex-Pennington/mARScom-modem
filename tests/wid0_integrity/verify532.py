# SPDX-License-Identifier: GPL-3.0-or-later
"""Check native guards and proposals against independent fits, then replay
only complete delivered blocks. Labels enter after the final decisions."""
from unittest.mock import patch
import json
import os
import sys
import numpy as np
import delay531
import lag531
import map529
import marker530
from gate530 import fit524, read, word, unpack, decode, choose, outcome
from close524 import heldout
from verify529 import metrics
from cache532 import observe, controls, root, dest
from trace529 import run


def admission(seed,g):
    path = delay531.dest/f'{seed}.pre'
    if not (delay531.dest/f'{seed}.ok').exists():
        delay531.profile(seed)
    assert (delay531.dest/f'{seed}.ok').read_text()==(root/str(seed)/'ready').read_text()
    data = np.fromfile(path)
    m,n,s,_,_,d = map(int,data[:6])
    assert (n,s,d)==(288,4,0)
    v = data[6:71]/data[38]
    peaks = [j for j in range(-31,32) if abs(j)>=8 and v[32+j]>max(v[31+j],v[33+j])]
    lag = max(peaks,key=lambda j:v[32+j])
    chips = data[71:71+2*n].view(complex)
    y = data[71+2*n:].reshape(m,1+2*n*s)[:,1:].copy().view(complex)
    k,one,two = fit524.basis(chips,lag)
    y = y[:,k]
    a = fit524.profile(y,one)[0][:,0].sum(1)
    b = fit524.profile(y,two)[0].sum(2)
    h = heldout(y,two)
    j = b.sum(0).argmin()
    lags = lag+fit524.offset[np.r_[j,h[:,0].astype(int)]]
    gains = np.stack([a-b[:,j],a-h[:,1]])/(abs(y)**2).sum()
    rounded = np.sign(lags)*np.floor(abs(lags)+.5)
    fitted = rounded[0] if gains.min()>0 and len(set(rounded))==1 else 0
    expected = np.vstack(([lag,fitted,v[32+lag],lags[0]],lags[1:],gains))
    np.testing.assert_allclose(g,expected,rtol=0,atol=1e-10)
    return float(abs(g-expected).max())


def audit(seed,d,indices,words,scores,arm):
    path = lag531.dest/str(seed)
    path.mkdir(exist_ok=True)
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    name = f'lag{d}'
    ok = path/f'{name}.ok'
    if not ok.exists():
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        LAG531=str(d),BANK530=str(path/name),TRACE529=str(path/name)):
            digest,(_,_,[out]),_ = run(t,order,p/'audio',True,lag531.dest/'probe')
        # This auxiliary decode can change EOM. Never return its payload.
        assert digest==sha and stock[:2]==out[:2]
        ok.write_text(sha)
    assert ok.read_text()==sha
    decisions,full = {},{}
    err = 0.
    for i in indices:
        key = i+1000*arm
        with patch.object(map529,'root',lag531.dest):
            z = map529.grid(seed,name,i)
        native,wide = [np.fromfile(path/f'{name}.{kind}.{i}').reshape(-1,2)
                       for kind in ('native','wide')]
        old = word(unpack(stock[-1])[i*40:i*40+40])
        assert int(native[0,0])==int(wide[0,0])==old and z.lag==d
        alt = int(native[1,0])
        fit,parent = map(int,wide[1:3,0])
        pool = {old,alt,parent}
        independent = {w:metrics(z,w)[3:]+1 for w in pool}
        assert {w for j,w in scores if j==key}==pool
        for w in pool:
            diff = abs(scores[key,w]-independent[w])
            assert np.all(diff<1e-10)
            err = max(err,float(diff.max()))
        margins = independent[parent]-np.maximum(independent[old],independent[alt])
        pick = parent if min(margins)>1e-10 else old
        assert words[key]==[alt,old,parent,parent,pick]
        long = choose(z,old,alt,fit,wide[2:10,0])
        print('vote',seed,d,i,'parent margin',np.round(1000*margins,4),
              'short/full change',old!=pick,old!=long,flush=True)
        if pick!=old:
            decisions[i] = pick
        if long!=old:
            full[i] = long
    return decisions,full,err


def replay(seed,stock,edits):
    p = root/str(seed)
    t,order,noise,sha,_ = json.loads((p/'receiver').read_text())
    expected = unpack(stock[-1])
    with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0'):
        for i,pick in edits.items():
            assert 0<=i and (i+1)*40<=stock[3]
            sl = slice(40*i,40*i+40)
            os.environ[f'VERIFY530_{i}'] = str(word(expected[sl]))
            os.environ[f'PATCH530_{i}'] = str(pick)
            expected[sl] = decode(pick)
        digest,(_,_,[out]),logs = run(t,order,p/'audio',True,marker530.dest/'probe')
    assert digest==sha
    assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(edits)
    if out[:5]!=stock[:5] or out[-1]!=np.packbits(expected).tobytes().hex():
        print('parser veto',seed,sorted(edits),flush=True)
        return stock
    return out


def eligible(seed,stock):
    if not all(stock[:3]) or stock[3]!=len(stock[-1])*4:
        return []
    indices = []
    for i in range(stock[3]//40):
        meta = np.fromfile(root/str(seed)/f'stock.{i}',count=7)
        if meta[1]==0 and .25<=meta[5]<.32 and meta[6]==1:
            indices.append(i)
    return indices


def test(seed):
    p = root/str(seed)
    _,[stock],_ = read(seed)
    g,words,scores,cost = observe(seed)
    peak,fitted = map(int,g[0,:2])
    indices = eligible(seed,stock)
    err = admission(seed,g) if peak else 0.
    if indices:
        assert peak or not words
    if not fitted:
        assert not words
    plans = [[{},{}],[{},{}]]
    if indices and fitted:
        for arm,d in enumerate(dict.fromkeys([fitted,peak])):
            short,full,e = audit(seed,d,indices,words,scores,arm)
            plans[arm] = [short,full]
            err = max(err,e)
        if peak==fitted:
            plans[1] = plans[0]
    cache = {():stock}
    rows = [stock]
    for pair in plans:
        for plan in pair:
            key = tuple(sorted(plan.items()))
            if key not in cache:
                cache[key] = replay(seed,stock,plan)
            rows.append(cache[key])
    mode = json.loads((p/'receiver').read_text())[0][8]
    ref = (p/'reference').read_text()
    results = [outcome(r,ref,mode) for r in rows]
    print(seed,mode,indices,peak,fitted,''.join(a for a,b in results),
          [sum(b) for a,b in results],flush=True)
    return dict(seed=seed,mode=mode,ids=stock[:2],end=stock[3],indices=indices,
                peak=peak,fitted=fitted,err=err,cost=cost,results=results)


def group(name,seeds):
    folder = dest/name
    folder.mkdir(exist_ok=True)
    rows = []
    for seed in seeds:
        path = folder/str(seed)
        if not path.exists():
            result = test(seed)
            temp = path.with_suffix('.partial')
            with temp.open('x') as out:
                json.dump(result,out,allow_nan=False)
            temp.rename(path)
        rows.append(json.loads(path.read_text()))
    from collections import Counter
    print(name,'inputs',len(rows),'eligible blocks',sum(len(r['indices']) for r in rows),
          'max diff',max(r['err'] for r in rows),'signal acquisition and WID',
          np.sum([r['ids'] for r in rows if r['mode']!='null'],axis=0))
    for j in range(1,5):
        counts = Counter()
        errors = np.zeros(3,int)
        for row in rows:
            a,b = row['results'][0],row['results'][j]
            counts[row['mode'],a[0]+b[0]]+=1
            assert len(a[1])==len(b[1])
            errors += [sum(a[1]),sum(b[1]),sum(y>x for x,y in zip(a[1],b[1]))]
        print(j,counts,errors)
    return rows


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        group('check',controls)
    elif sys.argv[1:]==['fresh']:
        from screen532 import cases
        from capture530 import capture
        specs = list(cases())
        for args in specs:
            capture(*args)
        group('fresh',[args[2] for args in specs])
    else:
        raise ValueError(sys.argv[1:])
