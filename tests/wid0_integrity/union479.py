# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected SHORT diagnosis. Run after cross479.build. Stock vs union.
Keep the refined result on a tie. Reject if a known repair or clean word
is lost. Extra list from equal L1-normalized observations is shadow only.
Reference scores are computed after selection and never enter the ranking."""
from cross479 import Path,shutil,subprocess,sub,fixture,score,ThreadPoolExecutor,os
import json

def build():
    root=Path('union479')
    shutil.copytree('cross479',root)
    b=root/'bench.cpp'
    b.write_text('#include <map>\n'+b.read_text())
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline std::vector<int> audit_bits;', '''inline std::vector<int> audit_bits;
inline thread_local std::vector<double> first1,first2;''')
    s=sub(s,'        std::vector<int> v = viterbi_tb(s1, s2, code);','''        first1=s1; first2=s2;
        std::vector<int> v = viterbi_tb(s1, s2, code);''')
    lo=s.index('            best={predict(initial,4),initial};')
    hi=s.index('    if(best.second!=initial)',lo)
    s=s[:lo]+r'''            std::map<uint64_t,double> cache;
            auto cv=[&](uint64_t w){
                auto it=cache.find(w);
                if(it!=cache.end())return it->second;
                return cache[w]=predict(w,4);
            };
            std::vector<uint64_t> first,second,mix;
            walsh_visit_paths(first1,first2,code,[&](const auto& v){first.push_back(pack(v));});
            walsh_visit_paths(s1,s2,code,[&](const auto& v){second.push_back(pack(v));});
            auto x=s1,y=s2;
            double n1=0,n2=0;
            for(int i=0;i<40;++i){
                n1+=std::abs(first1[i])+std::abs(first2[i]);
                n2+=std::abs(x[i])+std::abs(y[i]);
            }
            for(int i=0;i<40;++i){
                x[i]=n1*x[i]+n2*first1[i];
                y[i]=n1*y[i]+n2*first2[i];
            }
            walsh_visit_paths(x,y,code,[&](const auto& v){mix.push_back(pack(v));});
            auto extend=[&](auto candidate,const auto& words){
                for(auto w:words){
                    double p=cv(w);
                    if(p>candidate.first)candidate={p,w};
                }
                return candidate;
            };
            auto base=std::make_pair(cv(initial),initial);
            auto refinedBest=extend(base,second);
            best=extend(refinedBest,first);
            auto merged=cache;
            auto augmented=extend(best,mix);
            int idx=(block-in.start_sym)/(channels*kWalshLen);
            if(idx>=0 && size_t((idx+1)*40)<=audit_bits.size()){
                uint64_t ref=0;
                for(int k=0;k<40;k++)ref|=uint64_t(audit_bits.at(idx*40+(k+6)%40))<<k;
                auto err=[&](uint64_t w){return __builtin_popcountll(w^ref);};
                auto nearest=[&](const auto& words){
                    int d=40;
                    for(auto w:words)d=std::min(d,err(w));
                    return d;
                };
                double truth=predict(ref,4);
                int ahead=0;
                for(auto item:merged)ahead+=item.second>truth;
                std::fprintf(stderr,"union %d %zu %zu %zu %zu %d %d %d %d %d %d %d %d %.10f %.10f %.10f %.10f %d\n",
                    idx,first.size(),second.size(),mix.size(),merged.size(),nearest(first),nearest(second),
                    nearest(mix),err(initial),err(refinedBest.second),err(best.second),err(augmented.second),
                    ahead,truth,refinedBest.first,best.first,augmented.first,int(refinedBest.second!=best.second));
            }else std::fprintf(stderr,"outside\n");
        }
    }
'''+s[hi:]
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iunion479','-DM110D_WALSH_FING_THR=2.0',
                    'union479/bench.cpp','-o','union479/probe'],check=True)

KEYS="block nf nr nm unique first refined blend stock prior union augmented ahead truth prior_cv union_cv augmented_cv changed".split()
CROSSED={(4793027,4790011):(25,19),(4793058,4791001):(22,0),
         (4793164,4790011):(20,12),(4793164,4791001):(24,14),
         (4793197,4790011):(15,27),(4793197,4791001):(26,23)}

def trial(case,exe='union479/probe'):
    t,fade,noise,shadow=case
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise))
    env.pop('SHADOW479',None)
    if shadow:env['SHADOW479']='1'
    p=subprocess.run([exe,str(t[0]),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=300)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for l in sorted(lines):
        *meta,data=l.split(' ')
        arms.append([*map(int,meta[1:]),data])
    records=[dict(zip(KEYS,map(json.loads,l.split()[1:]),strict=True))
             for l in p.stderr.splitlines() if l.startswith('union ') and t[8]!='null']
    for r in records:
        assert r['nf']==r['nr']==r['nm']==1536
        off=10*r['block']
        if off+10<=len(ref) and not shadow:
            for a,k in zip(arms,['stock','union']):
                if a[2] and a[3]==len(ref)*4:
                    assert (int(a[-1][off:off+10],16)^int(ref[off:off+10],16)).bit_count()==r[k]
    return dict(seed=t[0],fade=fade,mode=t[8],snr=t[1],shadow=shadow,
                out=score([t,ref,arms])[:2],end=[a[3] for a in arms],rows=records,
                changed=arms[0][-1]!=arms[1][-1],cpu=[a[8] for a in arms])

def focus():
    cases=[([seed,-1,-75,-20,.5,-6,300,2700,'single','01'],fade,4790011,False)
           for seed,fade in CROSSED]
    cases.extend([([4760002,n,-75,-20,1,6,300,2700,m,'10'],4760002,4760002,shadow)
                  for n,m,shadow in [(-3,'single',False),(8,'dual',True)]])
    with ThreadPoolExecutor(4) as pool:
        for result in pool.map(trial,cases):
            if result['seed']!=4760002:
                r,=[a for a in result['rows'] if a['block']==6]
                assert (r['stock'],r['prior'])==CROSSED[result['seed'],result['fade']]
            print(json.dumps(result),flush=True)

if __name__=='__main__':
    build()
    focus()
