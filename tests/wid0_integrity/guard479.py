# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow gain training ablation after model479.build(). Single path only.
4 masks the entire convolution span, 5 removes only the held-out template
from training, leaving training observations in place. Score on original grid.
Report stock, refined, union Hamming errors, words above truth and score gap."""
from model479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json,CROSSED

def build():
    root=Path('guard479')
    shutil.copytree('model479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'for(int mode=1;mode<=3;++mode){','for(int mode:{1,4,5}){')
    s=sub(s,'    auto score = [&](uint64_t word) {','''    std::array<int,channels> which{};
    auto score = [&](uint64_t word) {''')
    s=sub(s,'            const auto& direct = bank[i][d][0];','''            which[i]=d;
            const auto& direct = bank[i][d][0];''')
    s=sub(s,'                if(k>=lo-guard/stride && k<hi+guard/stride)continue;','''                int margin=probe_mode==4 ? (pad+stride-1)/stride : guard/stride;
                if(k>=lo-margin && k<hi+margin)continue;
                if(probe_mode==5){
                    const auto& piece=bank[i][which[i]][0];
                    int j=k-piece.start;
                    cplx x=a[k];
                    if(j>=0 && j<int(piece.samples.size()))x-=piece.samples[j];
                    aa+=std::norm(x);
                    ay0+=std::conj(x)*y[k];
                    continue;
                }''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iguard479','-DM110D_WALSH_FING_THR=2.0',
                    'guard479/bench.cpp','-o','guard479/probe'],check=True)

def probe(case):
    t,fade,noise,idx=case
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise),INDEX479=str(idx),SHADOW479='1')
    p=subprocess.run(['guard479/probe',str(t[0]),'short',*map(str,t[1:])],env=env,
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
    assert int(d)==0 and set(rows)=={1,4,5}
    return [t[0],fade,t[8],t[1],idx,int(d),float(q),int(alt),rows]

if __name__=='__main__':
    build()
    cases=[([4760002,n,-75,-20,1,6,300,2700,m,'01'],4760002,4760002,4)
           for m,n in [('single',8),('single',-3)]]
    cases.extend(([seed,-1,-75,-20,.5,-6,300,2700,'single','10'],fade,4790011,6)
                 for seed,fade in CROSSED)
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(probe,cases):print(json.dumps(row),flush=True)
