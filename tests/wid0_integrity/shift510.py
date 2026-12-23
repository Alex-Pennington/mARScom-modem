# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-list timing falsification. Run after grid510.py. Single path only.
Keep all misses and absent probes. No timing or bits fed back to stock.
Reject +1 if any correct central list winner is damaged, or if worse
reference rank on fresh active cases. Record separately whether the word
is available. Check mean and maximizing across offsets as diagnostics."""
from grid510 import Grid,Path,subprocess,capture,ThreadPoolExecutor,json,cases,np
from cross510 import fixture
from fadecheck479 import src

def jobs():
    s=src.replace('4791001','5100111').replace('5100001','5106001').replace('5100128','5106128')
    Path('shiftprofile.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Igrid510','shiftprofile.cpp','-o','shiftprofile'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['./shiftprofile'],text=True).splitlines()]
    payloads=[s for s in range(5107001,5108001) if len(fixture(s))==90][:4]
    assert len(payloads)==len(fades)==4
    return ([(5101136,5100111,n,-1,False,False) for n in range(5106201,5106205)]
          + [(p,fades[i],5108001+i,snr,False,False) for i,p in enumerate(payloads) for snr in (-1,8)])

def summarize(t,idx):
    z=Grid(t,idx)
    grids=np.stack([z.scores(12,j,j) for j in range(3)])
    timing=int(np.argmax(grids[:,:-1].max(1)))-1
    return [idx,z.N,int(z.errors[z.ini]),bool(np.any(z.errors[:-1]==0)),timing,
            [z.summary(v)[:2] for v in [*grids,grids.mean(0),grids.max(0)]]]

if __name__=='__main__':
    work=jobs()
    with ThreadPoolExecutor(2) as pool:
        for t,r in zip(work,pool.map(capture,work)):
            assert len(r['extra'])<=1
            print(json.dumps([t[:4],r['endpoint'],r['errors'],[summarize(t,i) for i,_ in r['extra']]]),flush=True)
