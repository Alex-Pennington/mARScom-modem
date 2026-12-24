# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc causal check on the two newly observed, measurable weak stops.
Never insert a marker. Keep the stock pending rule and next-block requirement."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from prepare530 import compile_probe
from trace529 import change, root, os, run, json, np, unpack, source
from map529 import read,word,grid
from gate530 import support,choose,outcome,decode
from neighbor530 import folds
from verify529 import metrics
import stop531

dest = Path('pending531')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(source/d,dest/d)
    copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(h.read_text(),key,r'''
        if(weak_block && v!=refined && ip->input_bits==40 &&
           r.blocks_decoded==std::stoi(std::getenv("STOP531"))){
            auto before=std::stoull(std::getenv("BEFORE531"));
            auto first=std::stoull(std::getenv("FIRST531"));
            auto chosen=std::stoull(std::getenv("PICK531"));
            for(int k=0;k<40;k++){
                if(int((before>>k)&1)!=refined[k] || int((first>>k)&1)!=v[k])std::abort();
                v[k]=refined[k]=int((chosen>>k)&1);
            }
            std::fprintf(stderr,"pending531\n");
        }
''' + key))
    compile_probe(dest)


def decision(seed,i):
    z = grid(seed,'stock',i)
    if not z.lag or min(support(seed)[1])<=0 or min(folds(seed))<=0:
        return None
    path = root/str(seed)
    assert (stop531.dest/f'{seed}.ok').read_text()==(path/'ready').read_text()
    bank = np.fromfile(stop531.dest/f'{seed}.wide.{i}').reshape(-1,2)
    data = np.fromfile(path/f'stock.{i}',count=127)
    first,second,_ = map(word,data[7:].astype(int).reshape(3,40))
    assert second==int(bank[0,0]) and data[5]<.25 and first!=second
    wide,parent = map(int,bank[1:3,0])
    if parent!=wide or parent in (first,second):
        return None
    pool = set(map(int,bank[2:10,0]))|{first,second}
    value = metrics(z,parent)[3:]
    margin = min(float(min(value-metrics(z,w)[3:])) for w in pool-{parent})
    if min(1+value)<=0 or margin<=1e-10:
        return None
    return first,second,parent,margin


def trial(seed):
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    assert not stock[2] and all(stock[:2])
    i = stock[4]
    option = decision(seed,i)
    if not option:
        print(seed,'withheld')
        return
    first,before,chosen,margin = option
    with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                    FIRST531=str(first),BEFORE531=str(before),STOP531=str(i),PICK531=str(chosen)):
        digest,(_,_,[out]),logs = run(t,order,p/'audio',True,dest/'probe')
    assert digest==sha and out[:2]==stock[:2] and logs.count('pending531')==1
    bits = unpack(out[-1])
    np.testing.assert_array_equal(bits[:40*i],unpack(stock[-1]))
    if out[4]>i:
        np.testing.assert_array_equal(bits[i*40:i*40+40],decode(chosen))
    ref = (p/'reference').read_text()
    print(seed,'block',i,'minimum margin',margin,'endpoint',out[2:5],
          'result',outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed in [5310201,5310204,5310207,5310209]:
        trial(seed)
