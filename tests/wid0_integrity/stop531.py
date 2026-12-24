# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc audit of rejected blocks. Never resume or change parsing.
Log counterfactual two-path candidates only where delay was measurable."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from prepare530 import compile_probe
from probe530 import dest as source
from trace529 import change, root, os, run, json, np, unpack
from map529 import read,word,grid
from gate530 import support,choose
from verify529 import metrics

dest = Path('stop531')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(source/d,dest/d)
    copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(h.read_text(),key,r'''
        if(weak_block && v!=refined && ip->input_bits==40 && in.path_delay()){
            ref1=s1;ref2=s2;
            std::vector<double> raw(nbits),a,b;
            for(int j=0;j<nbits;j++)raw[j]=blk[(j*ip->increment)%nbits];
            if(!depuncture(raw,40,*wp,a,b))std::abort();
            expand524=true;
            const auto copy=walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,
                                           in.path_delay(),a,b,code,refined,ip->increment);
            expand524=false;
            if(copy!=refined)std::abort();
        }
''' + key))
    compile_probe(dest)


def diagnose(seed):
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    assert all(stock[:2]) and not stock[2]
    i = stock[4]
    data = np.fromfile(p/f'stock.{i}',count=127)
    a,b,c = data[7:].astype(int).reshape(3,40)
    assert data[0]==i and data[5]<.25 and (a!=b).any() and (b==c).all()
    z = grid(seed,'stock',i)
    cached = dest/f'{seed}.ok'
    if z.lag and not cached.exists():
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        BANK530=str(dest/str(seed))):
            digest,(_,_,[out]),_ = run(t,order,p/'audio',True,dest/'probe')
        assert sha==digest and out[:5]==stock[:5] and out[-1]==stock[-1]
        cached.write_text(digest)
    if z.lag:
        assert cached.read_text()==sha
        bank = np.fromfile(dest/f'{seed}.wide.{i}').reshape(-1,2)
        assert int(bank[0,0])==word(b)
        wide,parent = map(int,bank[1:3,0])
        pick = choose(z,word(b),word(a),wide,[parent])
    ref = unpack((p/'reference').read_text())
    assert np.array_equal(unpack(stock[-1]),ref[:40*i])
    truth = word(ref[40*i:40*i+40])
    def errors(w):
        return (int(w)^truth).bit_count()
    print(seed,i,'lag',z.lag,'quality and alt',data[5:7].tolist(),
          'first/refined',errors(word(a)),errors(word(b)))
    if z.lag:
        listed = bank[2:,0].astype(int)
        print('guard',min(support(seed)[1])>0,'truth rank',np.flatnonzero(listed==truth)+1,
              'nearest among eight',min(map(errors,listed[:8])),
              'parent/fit/vote errors',errors(parent),errors(wide),errors(pick),
              'oracle prediction advantage vs vote per thousand',
              np.round(1000*(metrics(z,truth)-metrics(z,pick))[3:],3),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed in (5310201,5310204,5310207,5310209):
        diagnose(seed)
