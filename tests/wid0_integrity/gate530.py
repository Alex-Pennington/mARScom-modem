# SPDX-License-Identifier: GPL-3.0-or-later
"""Test receiver-only recovery changes on complete blocks of delivered SHORT.
Use only private scratch. Read the reference after deciding and replaying."""
from unittest.mock import patch
import fit524
from capture530 import capture, archive, dest
from trace529 import root, unpack, run, os, np, sys, json
from map529 import grid, read, word
from bypass529 import decode
from short529 import choose


def support(seed):
    path = root/str(seed)
    if not (path/f'{seed}.pre').exists():
        return None, []
    with patch.object(fit524,'root',path):
        lag,_,chips,y = fit524.read(seed)
    k,one,two = fit524.basis(chips,lag)
    single = fit524.profile(y[:,k],one)[0][:,0].sum(1)
    dual = fit524.profile(y[:,k],two)[0].sum(2)
    j = dual.sum(0).argmin()
    gains = (single-dual[:,j])/(abs(y[:,k])**2).sum()
    return lag+fit524.offset[j],gains


def changed(seed,stock,traces):
    if not all(stock[:3]) or stock[3]!=4*len(stock[-1]) or not stock[6]:
        return []
    trace = traces['stock']
    changes = np.flatnonzero((trace[1]!=trace[2]).reshape(-1,40).any(axis=1))
    assert len(changes)==stock[6]
    return [int(i) for i in changes if 40*(i+1)<=stock[3]]


def candidates(seed,i,traces):
    path = root/str(seed)
    native,wide = [np.fromfile(path/f'bank.{kind}.{i}').reshape(-1,2)
                   for kind in ['native','wide']]
    _,b,c = traces['stock'][:,40*i:40*i+40]
    assert native[0,0]==wide[0,0]==word(b) and native[1,0]==word(c)
    return word(c),word(b),int(wide[1,0]),wide[2:10,0].astype(int)


def proposed(seed,blocks,traces):
    changes = {}
    for i in blocks:
        old,initial,wide,parents = candidates(seed,i,traces)
        pick = choose(grid(seed,'stock',i),old,initial,wide,parents)
        if pick!=old:
            changes[i] = (old,pick)
    return changes


def replay(seed,stock,edits):
    if not edits:
        return stock
    path = root/str(seed)
    t,order,noise,sha,_ = json.loads((path/'receiver').read_text())
    expected = unpack(stock[-1])
    with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0'):
        for i,(old,new) in edits.items():
            assert word(expected[40*i:40*i+40])==old
            expected[40*i:40*i+40] = decode(new)
            os.environ[f'OLD530_{i}'] = str(old)
            os.environ[f'EDIT530_{i}'] = str(new)
        digest,(_,_,[out]),logs = run(t,order,path/'audio',True,dest/'probe')
    assert digest==sha
    applied = [int(x.split()[1]) for x in logs if x.startswith('edit530 ')]
    if (sorted(applied)==sorted(edits) and out[:5]==stock[:5]
            and out[-1]==np.packbits(expected).tobytes().hex()):
        return out
    print(seed,'endpoint fallback',flush=True)
    return stock


def outcome(row,ref,mode):
    if not row[2]:
        return 'M',[]
    if mode=='null' or not all(row[:2]) or row[3]!=4*len(ref) or len(row[-1])!=len(ref):
        return 'W',[]
    delta = unpack(row[-1])^unpack(ref)
    return ('W' if delta.any() else 'E'),[int(delta[i:i+40].sum()) for i in range(0,len(delta),40)]


def test(seed):
    path = root/str(seed)
    sha,[stock],traces = read(seed)
    assert (path/'ready').read_text()==sha
    blocks = changed(seed,stock,traces)
    delay,gains = support(seed)
    allowed = len(gains)==4 and min(gains)>0
    # Log the unguarded choice even on rejected blocks for attribution.
    options = proposed(seed,blocks,traces)
    final = replay(seed,stock,options if allowed else {})
    t = json.loads((path/'receiver').read_text())[0]
    ref = (path/'reference').read_text()
    a,b = [outcome(row,ref,t[8]) for row in (stock,final)]
    print(seed,t[8],a[0]+b[0],blocks,delay,np.round(np.array(gains)*1000,3),
          'options',list(options),'gate',bool(allowed),'errors',a[1],b[1],flush=True)


def fresh():
    for j in range(2):
        yield [5282401,-3,75,20,1,0,450,2550,'dual','0'],1,5300101+j,5300201+j
    for j,(mode,ms,power,low,high) in enumerate([
            ('dual',1,0,450,2550),('dual',1,0,300,2350),
            ('dual',2,0,300,2700),('dual',2,-6,450,2550),
            ('dual',0.5,6,300,2350),('dual',1,-6,300,2700),
            ('single',1,0,450,2550),('null',1,0,300,2350)]):
        sign = (-1)**j
        ch = 5300301+j
        yield [ch,-3,75*sign,20*sign,ms,power,low,high,mode,'0'],1,5300401+j,ch if mode=='null' else 5300501+j


if __name__=='__main__':
    assert sys.argv[1:] in (['check'],['fresh'])
    for args in archive() if sys.argv[1]=='check' else fresh():
        capture(*args)
        test(args[2])
