# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the receiver timing loop on the exact saved inputs and verify replay."""
from pathlib import Path
import json
import os
import shutil
from hashlib import sha256
from unittest.mock import patch
from tempfile import TemporaryDirectory
from trace529 import change, root, run
from prepare530 import compile_probe
from suffix532 import dest

WORK = Path('clock537')
# seed, last agreeing anchor, disputed or control blocks, old private resume
CASES = [(5310204,2,(3,4),3),(5350502,4,(5,),1),(5360502,8,(9,),None),
         (5360503,1,(2,),None),(5351501,6,(7,8),None)]


def build():
    WORK.mkdir(mode=0o700,exist_ok=True)
    if (WORK/'probe').exists():
        return
    for folder in ('channel','m110d'):
        shutil.copytree(dest/folder,WORK/folder,dirs_exist_ok=True)
    shutil.copyfile(dest/'bench.cpp',WORK/'bench.cpp')
    h = WORK/'m110d/appd_walsh.h'
    key = '        const double recovery_timing = tau;'
    h.write_text(change(h.read_text(),key,key + r'''
        std::fprintf(stderr,"clock537 %ld %.17g\n",
                     (pos-in.start_sym)/(40*kWalshLen), recovery_timing);'''))
    compile_probe(WORK)


def trace(seed,resume):
    p = root/str(seed)
    t,order,noise,digest,[expected] = json.loads((p/'receiver').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest==(p/'ready').read_text()
    env = dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    folder,prefix = p,'stock'
    if resume is not None:
        folder,prefix = Path('mix535')/str(resume)/str(seed),'resume'
        tag,opts,expected = json.loads((folder/'validated').read_text())
        assert tag==digest and list(opts)==[str(resume)]
        old,pick,ok,_ = opts[str(resume)]
        assert ok
        env.update({f'PATCH530_{resume}':str(pick),f'VERIFY530_{resume}':str(old),
                    f'WEAK532_{resume}':'1'})
    target = WORK/(str(seed) if resume is not None else f'stock_{seed}')
    if target.exists():
        record = json.loads(target.read_text())
        assert record['sha']==digest and record['resume']==resume
        return record['tau']
    with TemporaryDirectory(dir=WORK) as tmp:
        with patch.dict(os.environ,**env,TRACE529=str(Path(tmp)/'grid')):
            sha,(_,_,[out]),logs = run(t,order,p/'audio',True,WORK/'probe')
        assert sha==digest and out==expected
        tau = []
        for line in logs:
            if line.startswith('clock537 '):
                _,i,v = line.split()
                assert int(i)==len(tau)
                tau.append(float(v))
        for i in range(len(tau)):
            assert (Path(tmp)/f'grid.{i}').read_bytes()==(folder/f'{prefix}.{i}').read_bytes()
    with target.open('x') as f:
        json.dump(dict(sha=sha,resume=resume,tau=tau),f)
    return tau


if __name__=='__main__':
    build()
    print('probe',sha256((WORK/'probe').read_bytes()).hexdigest(),flush=True)
    for s,a,indices,j in CASES:
        t = trace(s,j)
        print(s,len(t),[round(t[k],5) for k in (a,*indices)],flush=True)
