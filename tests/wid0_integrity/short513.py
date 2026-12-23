# SPDX-License-Identifier: GPL-3.0-or-later
"""On split votes supplement adjacent511 only when both short votes,
blind raw timing and raw profiled timing agree. Require incremental
exact gain on disjoint fades, no new wrong/loss/worsening/null accept.
The comparison uses the known synthetic passband and offset."""
from replay512 import read_candidates, test, fixture, ThreadPoolExecutor, json, Path, subprocess, src
from lag512 import infer,np
from refine513 import profile

def select(path,initial,change,votes):
    short,mean,long,wide = votes
    if change:
        return 'prior',short
    if short!=mean or short==initial or short==long==wide:
        return 'skip',initial
    z,r = read_candidates(path)
    k,s,_,_ = infer(z,np.eye(2))
    if int(r['word'][s.argmax()])!=short:
        return 'raw veto',initial
    top,scores,_,_,j = profile(z,k,lambda a:a)
    if np.sum(scores.max(0)==scores.max())!=1 or int(r['word'][top[j]])!=short:
        return 'profile veto',initial
    return 'extra',short

def panel(jobs):
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(lambda t:test(t,None,selector=select),jobs):
            print(json.dumps(row),flush=True)

def fresh():
    # Score only fade magnitudes before decoding, as in adjacent511.
    s = src.replace('4791001','5121098').replace('5100001','5131001').replace('5100128','5131128')
    s = s.replace('6*5120','8*5120')
    Path('replay512/short.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Ireplay512','replay512/short.cpp','-o','replay512/short'],check=True)
    fades = [int(l.split()[0]) for l in subprocess.check_output(['replay512/short'],text=True).splitlines()]
    seeds = [s for s in range(5132001,5133001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(s,fades[i],5133001+i,mode,snr) for i,s in enumerate(seeds)
            for mode,snr in [('single',8),('single',3),('null',8)]]

def heldout():
    panel([(5122009,5121098,n,'single',8) for n in range(5134001,5134005)]+fresh())

if __name__=='__main__':
    panel([(5122009,5121098,5123001,'single',8),(5107032,5106103,5113003,'single',8),
           (4790011,4790011,4790011,'single',-1),(4793197,4790011,4790011,'single',-1)])
