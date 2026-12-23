# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow after model479.build(). Freeze the direct gain training word.
The reference-trained comparison is an offline sensitivity test only.
Never apply any proposal. Compare counts above truth and gap on identical lists."""
from model479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json,CROSSED

def build():
    root=Path('common479')
    shutil.copytree('model479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'for(int mode=1;mode<=3;++mode){','for(int mode:{1}){')
    s=sub(s,'    auto predict=[&](uint64_t word,int radius=2){','''    std::vector<cplx> training;
    auto predict=[&](uint64_t word,int radius=2){''')
    s=sub(s,'                if(probe_mode==3)b[k]=a[k]*((k-lo)*1.0/width-0.5);','''                if(!training.empty()){
                    aa+=std::norm(training[k]);
                    ay0+=std::conj(training[k])*y[k];
                    continue;
                }
                if(probe_mode==3)b[k]=a[k]*((k-lo)*1.0/width-0.5);''')
    s=sub(s,'                for(auto item:merged)ahead+=item.second>truth;',r'''                for(auto item:merged)ahead+=item.second>truth;
                if(probe_mode==1 && !delay){
                    for(int fit=0;fit<3;fit++){
                        // All comparisons happen after the unmodified choice.
                        // Fit 0 uses the stock word, 1 the ordinary winner, 2 reference.
                        score(fit==0 ? initial : fit==1 ? best.second : ref);
                        training=a;
                        double fixed_truth=predict(ref,4);
                        int above=0;
                        double top=-1e20;
                        for(auto item:merged){
                            double value=predict(item.first,4);
                            above+=value>fixed_truth;
                            top=std::max(top,value);
                        }
                        std::fprintf(stderr,"fixed %d %d %.10f\n",fit,above,top-fixed_truth);
                    }
                    training.clear();
                }''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icommon479','-DM110D_WALSH_FING_THR=2.0',
                    'common479/bench.cpp','-o','common479/probe'],check=True)

def probe(case):
    t,fade,noise,idx=case
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise),INDEX479=str(idx),SHADOW479='1')
    p=subprocess.run(['common479/probe',str(t[0]),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=300)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for l in sorted(lines):
        *meta,data=l.split(' ')
        arms.append([*map(int,meta[1:]),data])
    assert arms[0][:5]==arms[1][:5] and arms[0][-1]==arms[1][-1]
    rows={}
    for l in p.stderr.splitlines():
        if l.startswith('mode '):
            _,mode,d,q,alt=l.split()
        elif l.startswith('fixed '):
            _,fit,num,gap=l.split()
            rows[['stock','winner','reference'][int(fit)]]=[int(num),float(gap)]
        elif l.startswith('union '):
            r=list(map(json.loads,l.split()[1:]))
            assert r[0]==idx and r[1:3]==[1536,1536]
            rows['per_word']=[r[12],round(r[15]-r[13],9)]
            assert r[10]==(CROSSED[(t[0],fade)][1] if idx==6 else 0)
    assert int(d)==0 and set(rows)=={'per_word','stock','winner','reference'}
    return [t[0],fade,t[8],t[1],idx,int(d),float(q),int(alt),rows]

if __name__=='__main__':
    build()
    cases=[([4760002,n,-75,-20,1,6,300,2700,m,'01'],4760002,4760002,4)
           for m,n in [('single',8),('single',-3)]]
    cases.extend(([seed,-1,-75,-20,.5,-6,300,2700,'single','10'],fade,4790011,6)
                 for seed,fade in CROSSED)
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(probe,cases):print(json.dumps(row),flush=True)
