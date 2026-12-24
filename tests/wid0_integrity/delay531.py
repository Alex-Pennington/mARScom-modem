# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc localization of a missed second path. No threshold change.
Compare the strongest eligible peak with the native floor and test it offline."""
from pathlib import Path
from shutil import copytree,copyfile
from unittest.mock import patch
from prepare530 import compile_probe
from probe530 import dest as source
from trace529 import change,root,run,json,np,os,unpack
from gate530 import fit524,read,word,grid,candidates
from check531 import evaluate
from close524 import heldout


dest = Path('delay531')


def build():
    dest.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        copytree(source/d,dest/d)
    copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_rx.h'
    s = change(h.read_text(),'if(path_delay && std::getenv("PRE530") && !pre_file){',
               'if(std::getenv("PRE530") && !pre_file){')
    h.write_text(s)
    compile_probe(dest)


def profile(seed):
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    path = dest/f'{seed}.pre'
    if not (dest/f'{seed}.ok').exists():
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        PRE530=str(path),TRACE529=str(dest/f'g{seed}')):
            digest,(_,_,[out]),_ = run(t,order,p/'audio',True,dest/'probe')
        assert sha==digest and out==stock
        (dest/f'{seed}.ok').write_text(sha)
    assert (dest/f'{seed}.ok').read_text()==sha
    data = np.fromfile(path)
    m,n,s,_,_,d = map(int,data[:6])
    assert n==288 and s==4 and d==0
    v = data[6:71]/data[38]
    peaks = [j for j in range(-31,32) if abs(j)>=8 and v[32+j]>max(v[31+j],v[33+j])]
    if not peaks:
        print(seed,'no eligible peak')
        return
    lag = max(peaks,key=lambda j:v[32+j])
    assert v[32+lag]<=.45
    chips = data[71:71+2*n].view(complex)
    y = data[71+2*n:].reshape(m,1+2*n*s)[:,1:].copy().view(complex)
    k,one,two = fit524.basis(chips,lag)
    y = y[:,k]
    a = fit524.profile(y,one)[0][:,0].sum(1)
    b = fit524.profile(y,two)[0].sum(2)
    ix = b.sum(0).argmin()
    held = heldout(y,two)
    energy = (abs(y)**2).sum()
    print(seed,'strongest lag, ratio',lag,round(v[32+lag],5),
          'shared',lag+fit524.offset[ix],np.round(1000*(a-b[:,ix])/energy,3),
          'nested',lag+fit524.offset[held[:,0].astype(int)],
          np.round(1000*(a-held[:,1])/energy,3),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed in [5311203,5310207,5310209]:
        profile(seed)
    # Only one delivered recovery change across the six follow-up inputs.
    for seed in [5311201,5311202,5311203,5311204,5311209,5311210]:
        _,[stock],tr=read(seed)
        if not(stock[2] and stock[6]):
            continue
        r = evaluate(seed,False)
        print(seed,r['results'])
        for i in r['blocks']:
            p = root/str(seed)
            ref = word(unpack((p/'reference').read_text())[40*i:40*i+40])
            native = np.fromfile(p/f'bank.native.{i}').reshape(-1,2)[2:,0].astype(int)
            x,y,w,parents = candidates(seed,i,tr)
            print(seed,i,'in native',ref in native,'nearest',min(int(v^ref).bit_count() for v in native[:8]),
                  'expanded best',w==ref,parents[0]==ref)
