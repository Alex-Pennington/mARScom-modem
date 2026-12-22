# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after predictive_panel.build(). No payload labels enter the receiver."""
from predictive_panel import Path,sub,subprocess,shutil,concurrent,json,jobs
root=Path('eom-trace')
def build():
    shutil.copytree('predictive',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(cv<=0){',r'''std::fprintf(stderr,"R %ld %d %.8f %.8f\n",(block-in.start_sym)/(channels*kWalshLen),delay,best.first-score(initial),cv);
            if(cv<=0){''')
    s=sub(s,'// Deep fades can leave','''const auto before=refined,first_pass=v;
        int nc=changes;
        // Deep fades can leave''')
    s=sub(s,'int Nin = ip->input_bits;',r'''int Nin = ip->input_bits;
        if(use_predict){
            auto word=[](const auto& bits){
                unsigned long long out=0;
                for(int i=0;i<40;i++)out=(out<<1)|bits[(i+34)%40];
                return out;
            };
            std::fprintf(stderr,"T %ld %.6f %.6f %d %d %llu %llu %llu\n",
                (pos-in.start_sym)/(nsym*kWalshLen)-1,bq,ag,alt_wins,changes-nc,
                word(first_pass),word(before),word(v));
        }''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ieom-trace','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)
def trace(t):
    p=subprocess.run(['eom-trace/check',str(t[0]),'short',*map(str,t[1:-1]),'01'],capture_output=True,text=True,check=True)
    truth,a,b=p.stdout.splitlines()
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    log=[]
    for l in p.stderr.splitlines():
        if l.startswith('R '):log.append(l)
        if l.startswith('T '):
            _,i,q,ag,alt,changed,*words=l.split()
            i=int(i)
            ref=int(bits[i*40:(i+1)*40],2)
            log.append([i,float(q),float(ag),int(alt),int(changed),*[(int(x)^ref).bit_count() for x in words]])
    return t[0],len(truth)*4,a.split()[4],b.split()[4],log
if __name__=='__main__':
    build()
    tasks=list(jobs())
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for row in pool.map(trace,[tasks[i-1] for i in (83,42,162,180,279,393,836)]):print(json.dumps(row),flush=True)
