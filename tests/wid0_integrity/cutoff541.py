# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the best candidate after each parent. Keep the original result
at eight. Compare both banks byte for byte before inspecting labels.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os
import shutil
from probe530 import dest,compile_probe,change
from trace529 import run,root,json,np,unpack
from map529 import word

OUT = Path('cutoff541')
CASES = [(5411503,5),(5410501,4),(5411501,8),(5390504,3),(5350501,4),
         (5410502,2),(5410504,3)]


def build():
    OUT.mkdir(mode=0o700,exist_ok=True)
    h = 'm110d/appd_walsh.h'
    src = (dest/h).read_text()
    key = '    constexpr int shortlist = 8;'
    src = change(src,key,'''    constexpr int shortlist = 12;
    std::vector<std::pair<double,uint64_t>> history{ranked.front()};''')
    key = '                best = std::max(best, std::make_pair(score(two), two));'
    start = src.index(key)
    stop = src.index('    auto predict=',start)
    assert src[start:stop].strip().endswith('}')
    src = src[:start]+key+'''
            }
        }
        history.push_back(best);
    }
    if(history.size()!=13)std::abort();
    best=history.at(8);
''' + src[stop:]
    key = '        if(expand524)return original;'
    src = change(src,key,'''        fp=std::fopen((name+".prefix").c_str(),"wbx");
        if(!fp)std::abort();
        for(auto item:history){put(item.second);put(item.first);}
        if(std::fclose(fp))std::abort();
''' + key)
    if not (OUT/'probe').exists():
        for name in ('channel','m110d'):
            shutil.copytree(dest/name,OUT/name,dirs_exist_ok=True)
        shutil.copyfile(dest/'bench.cpp',OUT/'bench.cpp')
        (OUT/h).write_text(src)
        compile_probe(OUT)
    assert (OUT/h).read_text()==src


def trace(s,i):
    p = root/str(s)
    t,order,noise,digest,[stock] = json.loads((p/'receiver').read_text())
    with TemporaryDirectory(dir=OUT) as tmp:
        base = Path(tmp)
        env = dict(PAYLOAD524=str(s),NOISE526=str(noise),SHIFT524='0',
                   TRACE529=str(base/'stock'),BANK530=str(base/'bank'),PRE530=str(base/'pre'))
        with patch.dict(os.environ,**env):
            sha,(_,_,[out]),_ = run(t,order,p/'audio',True,OUT/'probe')
        expected = stock.copy()
        expected[5] += len(list(p.glob('bank.wide.*')))
        assert sha==digest and out==expected
        for file in [*p.glob('bank.*'),*p.glob('stock.*')]:
            assert file.read_bytes()==(base/file.name).read_bytes()
        histories = []
        for family in ('native','wide'):
            name = f'bank.{family}.{i}'
            bank = np.fromfile(p/name).reshape(-1,2)
            series = np.fromfile(base/(name+'.prefix')).reshape(13,2)
            np.testing.assert_array_equal(series[8],bank[1])
            assert np.all(np.diff(series[:,1])>=0)
            histories.append((bank,series))
    ref = unpack((p/'reference').read_text())
    truth = word(ref[40*i:40*(i+1)])
    err = lambda w:int(int(w)^truth).bit_count()
    print(s,i,flush=True)
    for bank,series in histories:
        changes = [0]+list(np.flatnonzero(np.diff(series[:,0]))+1)
        print('prefix, errors, lead over rank one per thousand',
              [(int(j),err(series[j,0]),round(float(1000*(series[j,1]-series[0,1])),5))
               for j in changes],flush=True)
    if s==5411503:
        (a,x),(b,y) = histories
        assert a[9,0]==b[11,0] and int(int(a[9,0])^int(x[8,0])).bit_count()==2
        assert x[7,0]==y[9,0]==truth and x[8,0]==y[10,0]!=truth
        np.testing.assert_array_equal(x[8],y[10])


if __name__=='__main__':
    build()
    for case in CASES:
        trace(*case)
