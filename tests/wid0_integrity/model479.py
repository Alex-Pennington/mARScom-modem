# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow only. Compare direct and measured-delay two-template scores
on identical support, unchanged candidate lists and unchanged receiver output.
The third scoring mode fits a direct complex linear slope in the same window.
Check repairs and all clean controls. No truth in the decision."""
from union479 import Path,shutil,subprocess,sub,fixture,score,ThreadPoolExecutor,os,json,CROSSED

def build():
    root=Path('model479')
    shutil.copytree('union479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline std::vector<int> audit_bits;', '''inline std::vector<int> audit_bits;
inline thread_local int probe_mode=0;''')
    s=sub(s,'    if(delay) for (int i','    if(delay && !probe_mode) for (int i')
    s=sub(s,'    if(use_predict){\n        if(!delay){','    if(use_predict){\n        if(!delay || probe_mode){')
    s=sub(s,'                aa+=std::norm(a[k]);bb+=std::norm(b[k]);ab+=std::conj(a[k])*b[k];',
          '''                if(probe_mode==3)b[k]=a[k]*((k-lo)*1.0/width-0.5);
                aa+=std::norm(a[k]);bb+=std::norm(b[k]);ab+=std::conj(a[k])*b[k];''')
    s=sub(s,'            if(!delay){\n                if(aa<=1e-12)', '''            if(probe_mode==1 || (!delay && probe_mode!=3)){
                if(aa<=1e-12)''')
    s=sub(s,'            if(det<=1e-12)continue;', '''            if(det<=1e-12)return -1e20;
            if(probe_mode==3)for(int k=std::max(lo,0);k<std::min(hi,count);k++)
                b[k]=a[k]*((k-lo)*1.0/width-0.5);''')
    s=sub(s,'            (void)walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,0,s1,s2,code,refined,ip->increment);',
          r'''            int idx=(pos-nsym*kWalshLen-in.start_sym)/(40*kWalshLen);
            if(idx==std::atoi(std::getenv("INDEX479"))){
                int d=in.path_delay();
                for(int mode=1;mode<=3;++mode){
                    if(!d && mode==2)continue;
                    probe_mode=mode;
                    std::fprintf(stderr,"mode %d %d %.7f %d\n",mode,d,bq,alt_wins);
                    (void)walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,d,s1,s2,code,refined,ip->increment);
                }
                probe_mode=0;
            }''')
    # Do not feed diagnostic proposals into the native decoder.
    s=sub(s,'            if (recovery_delay || use_predict)','            if (recovery_delay)')
    s=sub(s,'            walsh_visit_paths(x,y,code,[&](const auto& v){mix.push_back(pack(v));});','            mix=second;')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Imodel479','-DM110D_WALSH_FING_THR=2.0',
                    'model479/bench.cpp','-o','model479/probe'],check=True)

def probe(case):
    t,fade,noise,idx=case
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise),INDEX479=str(idx),SHADOW479='1')
    p=subprocess.run(['model479/probe',str(t[0]),'short',*map(str,t[1:])],env=env,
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
        elif l.startswith('union '):
            r=list(map(json.loads,l.split()[1:]))
            assert r[0]==idx and r[1:3]==[1536,1536]
            rows[int(mode)]=[r[8],r[9],r[10],r[12],round(r[15]-r[13],9)]
    assert set(rows)==({1,2,3} if int(d) else {1,3})
    return [t[0],fade,t[8],t[1],idx,int(d),float(q),int(alt),rows]

if __name__=='__main__':
    build()
    cases=[([4760002,n,-75,-20,1,6,300,2700,m,'01'],4760002,4760002,4)
           for m,n in [('dual',8),('single',8),('single',-3)]]
    cases.extend(([seed,-1,-75,-20,.5,-6,300,2700,'single','10'],fade,4790011,6)
                 for seed,fade in CROSSED)
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(probe,cases):print(json.dumps(row),flush=True)
