# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic causal replay only. Never export an experimental delivery.
Compare fixing an earlier disagreement, undoing the marker overwrite and both."""
from pathlib import Path
import shutil
import json
import os
from unittest.mock import patch
import numpy as np
from prepare530 import compile_probe
from trace529 import root,source,run,marker,change
from gate530 import outcome,read,word,unpack,grid,decode
from neighbor530 import folds
from clock530 import ranking
from verify529 import metrics
import bypass529

dest = Path('marker530')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        shutil.copytree(source/d,dest/d)
    shutil.copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(h.read_text(),key,r'''
        if(ip->input_bits==40){
            auto k=std::to_string((pos-in.start_sym)/(nsym*kWalshLen)-1);
            if(auto edit=std::getenv(("PATCH530_"+k).c_str())){
                auto old=std::stoull(std::getenv(("VERIFY530_"+k).c_str()));
                auto replacement=std::stoull(edit);
                if(weak_block)std::abort();
                for(int j=0;j<40;j++){
                    if(refined[j]!=int((old>>j)&1))std::abort();
                    refined[j]=(replacement>>j)&1;
                }
                std::fprintf(stderr,"patch530 %s\n",k.c_str());
            }
        }
''' + key))
    compile_probe(dest)


def locate(stock,tr):
    if stock[2] or not all(stock[:2]) or not stock[6]:
        return
    a,b,c = tr
    hits = np.flatnonzero((np.lib.stride_tricks.sliding_window_view(b,32)==marker).all(axis=1))
    if not len(hits) or hits[0]%8:
        return
    end = int(hits[0])
    n = (end+71)//40
    def diff(x,y):
        return np.flatnonzero((x!=y).reshape(-1,40).any(1)[:n])
    changed,disagree = diff(b,c),diff(a,b)
    if len(changed)!=1 or len(disagree)!=1:
        return
    i,j = int(disagree[0]),int(changed[0])
    if i>=1 and 40*(i+2)<=end and j>=end//40:
        return end,i,j


def trial(seed):
    path = root/str(seed)
    sha,[stock],traces = read(seed)
    tr = traces['stock']
    found = locate(stock,tr)
    if not found:
        return
    end,i,j = found
    print(seed,'location',end,i,j,flush=True)
    t,order,noise,_,_ = json.loads((path/'receiver').read_text())
    if not (path/f'{seed}.pre').exists() or min(folds(seed))<=0:
        return
    if not (bypass529.dest/f'{seed}.ok').exists():
        bypass529.bank(seed)
    assert (bypass529.dest/f'{seed}.ok').read_text()==sha
    bank = bypass529.dest/f'{seed}.{i}'
    if not bank.exists():
        return
    def block(k):
        return slice(k*40,(k+1)*40)
    adjacent = sum(metrics(grid(seed,'stock',k),word(tr[2,block(k)]))
                   for k in (i-1,i+1)).reshape(2,3)
    clocks = adjacent.argmax(1)
    if clocks[0]!=clocks[1] or np.any(np.diff(np.sort(adjacent)[:,-2:])<=1e-10):
        return
    timing = clocks[0]
    old,body = np.fromfile(bank,count=4)[::2].astype(int)
    assert old==word(tr[2,block(i)])
    states,values = ranking(grid(seed,'stock',i),body)
    proposals = states[values.argmax(0)]
    repair = proposals[timing]
    restored = word(tr[1,block(j)])
    variants = {'marker':{j:restored},'earlier':{i:repair},
                'body+marker':{i:body,j:restored},'both':{i:repair,j:restored},
                'center+marker':{i:proposals[1],j:restored}}
    results = {}
    for name,edits in variants.items():
        expected = tr[2].copy()
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0'):
            for k,v in edits.items():
                os.environ[f'VERIFY530_{k}'] = str(word(expected[block(k)]))
                os.environ[f'PATCH530_{k}'] = str(v)
                expected[block(k)] = decode(v)
            digest,(_,_,[row]),logs = run(t,order,path/'audio',True,dest/'probe')
        assert digest==sha and row[:2]==stock[:2]
        assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(edits)
        stop = end if j in edits else len(expected)
        assert row[2:5]==[int(j in edits),end if j in edits else -1,
                          (end+71)//40 if j in edits else stock[4]]
        np.testing.assert_array_equal(unpack(row[-1]),expected[:stop])
        results[name] = row
    label = (path/'reference').read_text()
    print(seed,'clock',timing-1,[(k,outcome(v,label,t[8])) for k,v in results.items()],flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for path in sorted(root.glob('*/ready')):
        trial(int(path.parent.name))
