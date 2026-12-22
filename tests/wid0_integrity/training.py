# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from generation directory after rescore.py. Arms 8/9 diagnostic only."""
from rescore import sub
from pathlib import Path
import os,shutil,subprocess,concurrent.futures

def build(diag=True):
    root=Path('train-dev' if diag else 'train-test')
    shutil.copytree('rescore-build',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text().replace('arm==4 || arm==5','false').replace('arm==1 || arm==3 || arm==5','false')
    s=s.replace('arm==7','arm==7 || arm==9')
    s=sub(s,'std::vector<int> interleaved(nbits);','''auto train=v;
        if(arm==4 || arm==3 || arm==1) train=walsh_closed_path(s1,s2,code);
        std::vector<int> interleaved(nbits);''')
    s=s.replace('state |= v[(j - d + ip->input_bits) % ip->input_bits]','state |= train[(j - d + ip->input_bits) % ip->input_bits]',1)
    s=sub(s,'const int pair = code.out(state, v[j]);','const int pair = code.out(state, train[j]);')
    s=sub(s,'const int d = 2 * interleaved[2 * j] + interleaved[2 * j + 1];','''int d = 2 * interleaved[2 * j] + interleaved[2 * j + 1];
                    if (arm==5) d=2*(blk[2*j]<0)+(blk[2*j+1]<0);
                    if (arm==3 && (2*(blk[2*j]<0)+(blk[2*j+1]<0))!=d) continue;''')
    s=sub(s,'if (arm==6 || arm==7 || arm==9)','if (arm==6 || arm==7 || arm==9 || (arm==1 && train==v))')
    if diag:
        bench=root/'bench.cpp'
        bench.write_text(sub(bench.read_text(),'for (int c = 0; c < kWalshLen; ++c) {','''labels.push_back(dibit);
                for (int c = 0; c < kWalshLen; ++c) {'''))
        s=sub(s,'inline int arm=0;', 'inline std::vector<int> labels; inline int arm=0;')
        s=sub(s,'std::vector<double> rescored(nbits);',r'''const int base=int((pos-in.start_sym)/(nsym*kWalshLen)-1)*nsym;
        int bad=0;
        for(int j=0;j<nsym && base+j<int(labels.size());++j){
            int d=labels[base+j];
            bad+=d!=2*interleaved[2*j]+interleaved[2*j+1];
            if(arm==8 || arm==9){interleaved[2*j]=d>>1;interleaved[2*j+1]=d&1;}
        }
        std::fprintf(stderr,"A %d %d %d %.5f %d\n",arm,base/nsym,bad,bq,alt_wins);
        std::vector<double> rescored(nbits);''')
        s=sub(s,'// Deep fades can leave',r'''for(auto path:{train,refined}){
            std::fprintf(stderr,"P");
            for(int bit:path) std::fprintf(stderr,"%d",bit);
            std::fprintf(stderr,"\n");
        }
        // Deep fades can leave''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-Iscratch','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def inspect(task):
    seed,snr,hz,ppm=task
    arms='0745389261'
    p=subprocess.run(['train-dev/check',str(seed),'short',str(snr),str(hz),str(ppm)],env=dict(os.environ,ARMS=arms),capture_output=True,text=True,check=True)
    truth,*lines=p.stdout.splitlines()
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth))
    blocks={}
    for line in p.stderr.splitlines():
        if line.startswith('A '):
            _,a,i,bad,q,alt=line.split()
            i=int(i)
            blocks.setdefault(i,{})[a]=[int(bad),q,alt]
        if line.startswith(('P','F')):
            v=line[-6:]+line[1:-6]
            blocks[i][a].append(sum(x!=y for x,y in zip(v,bits[40*i:])))
    return [(seed,i,d) for i,d in blocks.items() if any(sum(v[3:]) for v in d.values())]
if __name__=='__main__':
    build()
    tasks=[(4570002,-3,75,20),(4550021,8,0,0),(4550023,8,0,0),(4540019,-3,75,0),(4540008,-3,75,20),(4560009,-3,-75,-20),(4560017,-3,-75,-20),(4570019,-3,75,20),(4560010,-3,75,20),(4560016,-3,-75,-20),(4560019,-3,-75,-20)]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for cases in pool.map(inspect,tasks):
            for seed,i,d in cases:
                if '0' in d:print(seed,i,d['0'], ' '.join(a+':'+str(v[4:]) for a,v in d.items() if a!='0'),flush=True)
