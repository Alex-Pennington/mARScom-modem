# SPDX-License-Identifier: GPL-3.0-or-later
"""Exposed delay ablation. Apply only a checked complete block through the
unchanged parser. Receiver-derived lags from delay531, never a default."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from prepare530 import compile_probe
from probe530 import dest as source
from trace529 import change,root,run,json,np,os,unpack
from gate530 import choose,word,decode,outcome
from verify529 import metrics
import marker530, map529

dest = Path('lag531')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(source/d,dest/d)
    copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_rx.h'
    h.write_text(change(h.read_text(),'        return path_delay;',
                        '        return path_delay ? path_delay : std::stoi(std::getenv("LAG531"));'))
    compile_probe(dest)


def trial(d):
    seed = 5311203
    i = 3
    p = root/str(seed)
    path = dest/str(seed)
    path.mkdir(exist_ok=True)
    name = f'lag{d}'
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    assert all(stock[:3]) and stock[3]==4*len(stock[-1]) and not stock[5] and 40*(i+1)<=stock[3]
    env = dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    if not (path/f'{name}.ok').exists():
        with patch.dict(os.environ,**env,LAG531=str(d),BANK530=str(path/name),TRACE529=str(path/name)):
            digest,(_,_,[out]),_ = run(t,order,p/'audio',True,dest/'probe')
        assert digest==sha and stock[:5]==out[:5]
        (path/f'{name}.ok').write_text(sha)
    assert (path/f'{name}.ok').read_text()==sha
    with patch.object(map529,'root',dest):
        z = map529.grid(seed,name,i)
    assert z.lag==d
    old = word(unpack(stock[-1])[i*40:i*40+40])
    native,wide = [np.fromfile(path/f'{name}.{k}.{i}').reshape(-1,2)
                   for k in ('native','wide')]
    assert int(native[0,0])==int(wide[0,0])==old
    alt = int(native[1,0])
    fit,parent = map(int,wide[1:3,0])
    pick = choose(z,old,alt,parent,[])
    full = choose(z,old,alt,fit,wide[2:10,0])
    final = stock
    if pick!=old:
        with patch.dict(os.environ,**env,PATCH530_3=str(pick),VERIFY530_3=str(old)):
            digest,(_,_,[final]),logs = run(t,order,p/'audio',True,marker530.dest/'probe')
        expected = unpack(stock[-1])
        expected[40*i:40*i+40] = decode(pick)
        assert sha==digest and logs.count('patch530 3')==1 and final[:5]==stock[:5]
        np.testing.assert_array_equal(unpack(final[-1]),expected)
    ref = (p/'reference').read_text()
    truth = word(unpack(ref)[40*i:40*i+40])
    print(seed,d,'truth native / expanded',[truth in v[2:,0] for v in (native,wide)],
          'errors old native parent fit pick full',[(w^truth).bit_count() for w in (old,alt,parent,fit,pick,full)],
          'predict vs old',np.round(1000*(metrics(z,pick)-metrics(z,old))[3:],3),
          'end',final[3],outcome(final,ref,t[8]),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    if not (marker530.dest/'probe').exists():
        marker530.build()
    for d in (-11,-10):
        trial(d)
