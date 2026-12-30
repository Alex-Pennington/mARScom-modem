# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional union agreement outside recovery, on frozen paired inputs."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from agree603ad import (agree,build,change,run,image,MANIFEST,json,score,reduced,
                        panel as controls)
from select603ac import cases

CELL = [-3,-75,-20,1,0,300,2350,'dual']


def restrict(s):
    k = '        // Deep fades can leave a valid Short block boundary'
    return change(agree(s),k,r'''
        if(trial603 && ip->input_bits==40 && !weak_block && bq<0.32 && !alt_wins){
            auto first603=train603(v);
            auto second603=train603(refined);
            if(first603==second603 && refined!=first603){
                std::fprintf(stderr,"Replace603 %ld %.12g\n",pos-nsym*kWalshLen,bq);
                refined=first603;
            }
        }
'''+k)


def panel(root):
    rows = {t[0]:(order,t,truth,p) for order,(t,truth,p) in cases(root)}
    rows.update({t[0]:(order,t,truth,p) for order,(t,truth,p) in controls(root)})
    for seed in (4900245,4806902,4801301):
        yield rows[seed]
    data = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        eligible = [r for i in range(648)
                    for r in json.loads(data[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                    if (order==1 or r[0][0]>=4900016) and r[0][1:9]==CELL
                    and not r[2][0][5] and r[2][0][3]==len(r[1])*4]
        exact = [r for r in eligible if score(r)=='EEE']
        wrong = [r for r in eligible if score(r)=='WWW']
        assert (len(exact),len(wrong))==((29,3) if order==1 else (30,4))
        for r in [exact[0],exact[-1],*wrong]:
            yield order,*reduced(r)


def check(root,d):
    build(d,restrict)
    n = 0
    for order,t,truth,(stock,pred) in panel(root):
        seed = t[0]
        with TemporaryDirectory() as tmp:
            _,(_,ref,(candidate,)),log = run(t[:-1]+['2'],order,Path(tmp)/'wave',exe=d/'probe')
        assert ref==truth and stock[:5]==pred[:5] and stock[:4]==[1,1,1,len(truth)*4]
        errors = [(int(x[-1],16)^int(truth,16)).bit_count() if len(x[-1])==len(truth)
                  else None for x in (stock,pred,candidate)]
        changes = [line.split()[1:] for line in log if line.startswith('Replace603 ')]
        markers = stock[:5]==candidate[:5]
        print(seed,errors,'same marker',markers,'changes',changes,flush=True)
        if not markers or (candidate[-1]!=truth and (n<3 or candidate[-1]!=stock[-1])):
            print('reject',seed)
            return
        n += 1
    assert n==14
    print('selected screen passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
