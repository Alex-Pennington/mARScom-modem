# SPDX-License-Identifier: GPL-3.0-or-later
"""Fresh paired screen. Require >=2 distinct winning seeds per rule, no exact
losses or new wrongs in any cell, zero null deliveries. Replicate separately.
0 stock, 1 quality extension, 2 first-pass protection, 3 soft combination."""
import delay_trace as d
from rescore import sub,Path,subprocess,concurrent,json,Counter
def build():
    d.build(False)
    root=Path('delay-test')
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline void decode_walsh(', 'inline int admission_arm=0;\ninline void decode_walsh(')
    s=sub(s,'// Deep fades can leave',r'''if(ip->input_bits==40 && bq>=0.32 && bq<0.42 && v!=refined && admission_arm>=2){
            std::vector<double> x1,x2;
            for(int n=0;n<nbits;n++)coded[n]=blk[(long(n)*ip->increment)%nbits];
            if(!depuncture(coded,ip->input_bits,*wp,x1,x2))return;
            if(walsh_closed_path(x1,x2,code)==v){
                if(admission_arm==2)refined=v;
                else{
                    double a=1e-12,b=1e-12;
                    for(int j=0;j<40;j++){
                        a+=std::abs(x1[j])+std::abs(x2[j]);
                        b+=std::abs(s1[j])+std::abs(s2[j]);
                    }
                    for(int j=0;j<40;j++){
                        x1[j]+=a/b*s1[j]; x2[j]+=a/b*s2[j];
                    }
                    if(walsh_closed_path(x1,x2,code)==v)refined=v;
                }
            }
        }
        // Deep fades can leave''')
    s=sub(s,'!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins','!weak_block && (bq < 0.32 || (admission_arm==1 && bq<0.42 && v!=refined)) && ip->input_bits == 40 && alt_wins')
    h.write_text(s)
    h=root/'m110d/appd_rx.h'
    h.write_text(sub(h.read_text(),'int calls=0;', 'admission_arm=selected; int calls=0;'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Idelay-test','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)
def trial(job):
    t,m=job
    return [t,m,d.run(t,m,'0123',False)[0]]
def panel(base):
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('admit%d.jsonl'%base,'x') as f:
        for snr,m,n in [(8,'dual',64),(-3,'dual',32),(8,'single',16),(-3,'single',16),(-3,'null',16)]:
            jobs=[((base+i,snr,k*75,k*20),m) for i in range(1,n+1) for k in ([1] if m=='null' else [1,-1])]
            counts=Counter()
            for row in pool.map(trial,jobs):
                print(json.dumps(row),file=f,flush=True)
                counts[''.join(x[0] for x in row[2])]+=1
            print(snr,m,counts,flush=True)
if __name__=='__main__':
    build()
    for t in [(4640014,8,-75,-20),(4640021,8,75,20)]:print(trial((t,'dual')),flush=True)
    panel(4650000)
