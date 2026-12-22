# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after rescore.py in a WID 0 generation directory."""
from rescore import sub,Path,shutil,subprocess,json,concurrent
import os

def build(diag):
    root=Path('position-dev' if diag else 'position-clean')
    shutil.copytree('rescore-build',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    for cond in ['arm==2 || arm==3 || arm==7','arm==4 || arm==5','arm==1 || arm==3 || arm==5','arm==6 || arm==7']:
        s=sub(s,cond,'false')
    s=sub(s,'std::vector<double> rescored(nbits);','''std::vector<int> other(nbits);
        if(arm==9 || arm==2){
            auto c=walsh_closed_path(s1,s2,code);
            for(int j=0;j<nsym;++j){
                int state=0;
                for(int k=1;k<=6;++k) state|=c[(j-k+nsym)%nsym]<<(k-1);
                int pair=code.out(state,c[j]);
                other[(2L*j*ip->increment)%nbits]=pair&1;
                other[((2L*j+1)*ip->increment)%nbits]=(pair>>1)&1;
            }
        }
        std::vector<double> rescored(nbits);''')
    inject=''
    if diag:
        bench=root/'bench.cpp'
        bench.write_text(sub(bench.read_text(),'for (int c = 0; c < kWalshLen; ++c) {','''labels.push_back(dibit);
                for (int c = 0; c < kWalshLen; ++c) {'''))
        s=sub(s,'inline int arm=0;', 'inline std::vector<int> labels; inline int arm=0;')
        inject='''const int base=int((pos-in.start_sym)/(nsym*kWalshLen)-1)*nsym;
                    if ((arm==5 || arm==1+(lag-1)/2) && base+j<int(labels.size())) d=labels.at(base+j);'''
    s=sub(s,'const int d = 2 * interleaved[2 * j] + interleaved[2 * j + 1];','''int d = 2 * interleaved[2 * j] + interleaved[2 * j + 1];
                    const int lag=std::abs(j-i);
                    '''+inject)
    s=sub(s,'const double weight = radius + 1 - std::abs(j - i);','''double weight=radius+1-lag;
                    if (arm==6) weight=std::min(5.0,weight);
                    const int hard=2*(blk[2*j]<0)+(blk[2*j+1]<0);
                    if (((arm==7 && lag<=2)||(arm==8 && lag>=5)) && hard!=d) weight*=0.25;
                    if ((arm==9 || (arm==2 && lag>=3 && lag<=4)) && d!=2*other[2*j]+other[2*j+1]) weight*=0.25;''')
    if diag: s=s.replace("arm==9 || arm==2","arm==9").replace("(arm==9 || (arm==2 && lag>=3 && lag<=4))","arm==9")
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-Iscratch','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def trial(task,diag=True,arms='0123456789'):
    if not diag and set(arms)-set('026789'): raise ValueError(arms)
    seed,snr,hz,ppm=task
    cmd=['position-dev/check' if diag else 'position-clean/check',str(seed),'short',str(snr),str(hz),str(ppm)]
    p=subprocess.run(cmd,env=dict(os.environ,ARMS=arms),capture_output=True,text=True,check=True,timeout=120)
    truth,*lines=p.stdout.splitlines()
    records=[x.split(' ') for x in lines if x.startswith('D ')]
    if not records:
        if lines[-2].split()[1:3]!=['0','0']:raise ValueError(task)
        return ['M']*len(arms)
    if ''.join(x[1] for x in records)!=arms or len({tuple(x[2:5]) for x in records})!=1:raise ValueError(task)
    def score(x):
        if int(x[5])<0:return 'M'
        if x[3:5]==['1','1'] and x[6]==truth and int(x[5])==4*len(truth):return 'E'
        return 'W'+str(sum((a^b).bit_count() for a,b in zip(bytes.fromhex(truth),bytes.fromhex(x[6]))))
    return list(map(score,records))

def cohort():
    selected=[]
    for name in ('path_panel','closed_confirm'):
        rows=list(map(json.loads,Path(name+'.jsonl').read_text().splitlines()))
        for r in rows:
            if r[-1][0]=='W':
                selected.append(r[:-1])
                selected.append(next(x[:-1] for x in rows if x[-1][0]=='E' and x[1:4]==r[1:4] and x[:-1] not in selected))
    return selected+[[4570002,-3,75,20]]

if __name__=='__main__':
    build(True)
    tasks=cohort()
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for i,(task,row) in enumerate(zip(tasks,pool.map(trial,tasks))):
            if row[0][0]!=('W' if i<28 and i%2==0 else 'E'): raise ValueError(task)
            print(*task,*row,flush=True)
