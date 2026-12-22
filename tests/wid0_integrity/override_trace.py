# SPDX-License-Identifier: GPL-3.0-or-later
"""After generate.py. Labels are computed outside the receiver."""
from rescore import Path,sub,shutil,subprocess,json,concurrent,Counter
held=r'''
    auto predict=[&](uint64_t word){
        score(word); // fill direct and delayed templates
        const auto& y=received[timing_radius];
        double err=0;
        int width=kWalshLen*in.sps/stride;
        for(int i=0;i<channels;i++){
            int lo=i*width-first/stride, hi=lo+width;
            double aa=0,bb=0;
            cplx ab{},ay0{},by0{};
            for(int k=std::max(0,lo-2*width);k<std::min(count,hi+2*width);k++){
                if(k>=lo-guard/stride && k<hi+guard/stride)continue;
                aa+=std::norm(a[k]);bb+=std::norm(b[k]);ab+=std::conj(a[k])*b[k];
                ay0+=std::conj(a[k])*y[k];by0+=std::conj(b[k])*y[k];
            }
            double det=aa*bb-std::norm(ab);
            if(det<=1e-12)continue;
            cplx g=(bb*ay0-ab*by0)/det,h=(aa*by0-std::conj(ab)*ay0)/det;
            for(int k=std::max(lo,0);k<std::min(hi,count);k++)
                err+=std::norm(y[k]-g*a[k]-h*b[k]);
        }
        return 1-err/(energy[timing_radius]+1e-12);
    };
    bool triple=equal_first && pack(walsh_closed_path(s1,s2,code))==initial;
    double margin=best.first-score(initial);
    double cv=best.second==initial?0:predict(best.second)-predict(initial);
'''
def inject(root,rule):
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'const std::vector<int>& original, int increment)', 'const std::vector<int>& original, int increment, bool equal_first)')
    s=sub(s,'s1, s2, code, refined, ip->increment);','s1, s2, code, refined, ip->increment,v==refined);')
    s=sub(s,'std::vector<int> result(channels);',held+rule+'\n    std::vector<int> result(channels);')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)
def build():
    root=Path('override')
    shutil.copytree('scratch',root,dirs_exist_ok=True)
    inject(root,r'''std::fprintf(stderr,"OV %ld %llu %llu %d %.10f %.10f\n",(block-in.start_sym)/(channels*kWalshLen),(unsigned long long)initial,(unsigned long long)best.second,triple,margin,cv);''')
def trace(t):
    seed,n,h,p=t
    args=[str(seed),'short',str(n),str(h),str(p)]
    def run(exe):return subprocess.run([exe,*args],capture_output=True,text=True,check=True,timeout=120)
    r=run('override/check')
    assert r.stdout==run('scratch/b2').stdout
    truth,meta,got=r.stdout.splitlines()
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    events=[]
    for line in r.stderr.splitlines():
        if not line.startswith('OV '):continue
        _,i,a,b,tr,margin,cv=line.split()
        i=int(i)
        if not 0<=i<len(bits)//40:
            events.append([i,-1,-1,int(tr),float(margin),float(cv)])
            continue
        ref=sum(int(bits[40*i+(j+6)%40])<<j for j in range(40))
        events.append([i,(int(a)^ref).bit_count(),(int(b)^ref).bit_count(),int(tr),float(margin),float(cv)])
    return t,meta,events
if __name__=='__main__':
    build()
    jobs=[(4660100,8,-75,-20),(4620028,-3,-75,-20)]
    jobs+=[(i,-3,75*k,20*k) for i in range(4610001,4610065) for k in (1,-1)]
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('overrides.jsonl','x') as f:
        for row in pool.map(trace,jobs):
            print(json.dumps(row),file=f,flush=True)
            if row[2]:print(row[0],row[2],flush=True)
