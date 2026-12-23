# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain ten missing endpoints from rebuild479. Observe weak block 6
even if it will be rejected. Leave all stop conditions intact."""
from model479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json

def build():
    root=Path('stop479')
    shutil.copytree('model479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'for(int mode=1;mode<=3;++mode){','for(int mode:{1}){')
    s=sub(s,'ip->input_bits==40 && !weak_block','ip->input_bits==40')
    s=sub(s,'        if (weak_block && v != refined) break;',r'''        if (weak_block && v != refined) {
            std::fprintf(stderr,"disagree %ld %.9f %d\n",(pos-in.start_sym)/(nsym*kWalshLen)-1,bq,alt_wins);
            break;
        }''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Istop479','-DM110D_WALSH_FING_THR=2.0',
                    'stop479/bench.cpp','-o','stop479/probe'],check=True)

def run(case):
    seed,fade,noise=case
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise),INDEX479='6',SHADOW479='1')
    p=subprocess.run(['stop479/probe',str(seed),'short','-1','-75','-20','.5','-6','300','2700','single','1'],
                     env=env,capture_output=True,text=True,check=True,timeout=240)
    ref,a=p.stdout.splitlines()
    assert ref==fixture(seed) and a.split()[3:5]==['0','-1']
    out=[seed,noise,a.split()[1:6]]
    for l in p.stderr.splitlines():
        if l.startswith(('disagree ','mode ')):out.append(l)
        if l.startswith('union '):
            r=list(map(json.loads,l.split()[1:]))
            assert r[0]==6
            out.append([r[8],r[6],min(r[5],r[6],r[8]),r[9],r[10],r[12]])
    return out

if __name__=='__main__':
    build()
    cases=[(seed,fade,4794000+n) for seed,fade,missing in
           [(4793027,4790011,[1,2,3,6,7,8]),(4793058,4791001,[2,5,6,8])] for n in missing]
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(run,cases):print(json.dumps(row),flush=True)
