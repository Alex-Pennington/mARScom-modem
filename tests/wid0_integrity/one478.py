# SPDX-License-Identifier: GPL-3.0-or-later
"""SHORT diagnostic on top of predictive_panel.build, using a private directory.
Arm 0 stock. Arm 1 ranks refined paths if the measured delay is zero.
Freeze the +/-2-symbol held-out fit. A wider fit is diagnostic only.
Reject on failed target, clean block damage, exact loss, new wrong or null accept.
Labels used only after selecting a word. No production edits."""
from pathlib import Path
import shutil, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from predictive_panel import sub
from pool_worker import score
from payload_audit import fixture

def build():
    root=Path('one478')
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'const auto code = ConvCode::make(false);',
                     'audit_bits=bits; const auto code = ConvCode::make(false);'))
    s=sub(h.read_text(),'inline std::vector<int> walsh_recover(','''inline std::vector<int> audit_bits;
inline std::vector<int> walsh_recover(''')
    s=sub(s,'            // A corrupt first codeword','''            auto refined1=s1,refined2=s2;
            // A corrupt first codeword''')
    s=sub(s,'            if (recovery_delay)\n                refined = walsh_recover', '''            if(!recovery_delay && use_predict){
                s1=refined1; s2=refined2;
            }
            if (recovery_delay || use_predict)
                refined = walsh_recover''')
    s=sub(s,'            const double det = aa * bb - std::norm(ab);','''            if(!delay){
                if(aa>1e-12)for(int j=0;j<alignments;++j)explained[j]+=std::norm(ay[j])/aa;
                continue;
            }
            const double det = aa * bb - std::norm(ab);''')
    s=sub(s,'    for (int i = 0; i < std::min(shortlist,','    if(delay) for (int i = 0; i < std::min(shortlist,')
    s=sub(s,'auto predict=[&](uint64_t word)','auto predict=[&](uint64_t word,int radius=2)')
    s=sub(s,'lo-2*width','lo-radius*width')
    s=sub(s,'hi+2*width','hi+radius*width')
    s=sub(s,'            double det=aa*bb-std::norm(ab);','''            if(!delay){
                if(aa<=1e-12)return -1e20;
                cplx g=ay0/aa;
                for(int k=std::max(lo,0);k<std::min(hi,count);k++)err+=std::norm(y[k]-g*a[k]);
                continue;
            }
            double det=aa*bb-std::norm(ab);''')
    i=s.index('    if(best.second!=initial){')
    j=s.index('    std::vector<int> result(channels);',i)
    s=s[:i]+r'''    if(use_predict){
        auto ordinary=best;
        auto wider=best;
        std::vector<double> vals;
        if(!delay){
            best={predict(initial),initial};
            wider={predict(initial,4),initial};
            for(auto item:ranked){
                auto w=item.second;
                double p=predict(w),q=predict(w,4);
                vals.push_back(p);
                if(p>best.first)best={p,w};
                if(q>wider.first)wider={q,w};
            }
        }
        // Selection finished. Audit only in the transmitted block range.
        int idx=(block-in.start_sym)/(channels*kWalshLen);
        if(idx>=0 && size_t((idx+1)*40)<=audit_bits.size()){
            uint64_t ref=0;
            for(int k=0;k<40;++k)ref|=uint64_t(audit_bits.at(idx*40+(k+6)%40))<<k;
            auto errors=[&](uint64_t w){return __builtin_popcountll(w^ref);};
            double pr=predict(ref);
            int higher=0,near=40;
            for(auto p:vals)higher+=p>pr;
            for(auto item:ranked)near=std::min(near,errors(item.second));
            std::fprintf(stderr,"audit %d %d %zu %d %d %d %d %d %d %.9f %.9f %.9f %.9f %.9f\n",
                idx,delay,ranked.size()-1,near,errors(initial),errors(ordinary.second),
                errors(best.second),errors(wider.second),higher,score(ref),ordinary.first,
                pr,predict(initial),predict(best.second));
        }
    }
    if(best.second!=initial)changes++;
'''+s[j:]
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ione478','-DM110D_WALSH_FING_THR=2.0',
                    'one478/bench.cpp','-o','one478/probe'],check=True)

FIELDS='block delay paths nearest original ordinary selected wide higher ref_fit best_fit ref_cv orig_cv selected_cv'.split()

def trial(t):
    p=subprocess.run(['one478/probe',str(t[0]),'short',*map(str,t[1:])],
                     capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for x in sorted(lines):
        *f,data=x.split(' ')
        arms.append([*map(int,f[1:]),data])
    audit=[]
    for line in p.stderr.splitlines():
        if line.startswith('audit ') and t[8]!='null':
            row=dict(zip(FIELDS,map(json.loads,line.split()[1:]),strict=True))
            assert row['paths']==1536
            audit.append(row)
    return dict(t=t,out=score([t,ref,arms]),ends=[x[3] for x in arms],
                cpu=[x[8] for x in arms],audit=audit)

def run(rows):
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(trial,rows):
            print(json.dumps(row),flush=True)

def focus():
    run([[4760002,n,-75,-20,1,6,300,2700,m,'10'] for m,n in
         [('single',-3),('dual',-3),('dual',8),('null',-3)]])

def controls():
    run([[4780001+j,-3,75*k,20*k,1,0,300,2700,'single','01' if j%4 in (0,3) else '10']
         for j in range(12) for k in [(-1)**j]])

if __name__=='__main__':
    build()
    focus()
    controls()
