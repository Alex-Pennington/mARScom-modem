# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded screening only. After count479.build(). Preserve stock deliveries.
For a count-based rescue require R=4 direct refined-list agreement on
every first-vs-final disagreement across the payload and EOM. Veto a
missing check or nonzero delay. Never substitute a proposed word.
Reject any new wrong, exact loss or null accept. Require independent
positive evidence. Decoder truth labels are evaluated only afterwards."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json

def build():
    root=Path('confirm479')
    shutil.copytree('count479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(idx==std::atoi(std::getenv("INDEX479"))){','if(v!=refined){')
    s=sub(s,'for(int mode=1;mode<=3;++mode){','for(int mode:{1}){')
    s=sub(s,'            auto merged=cache;',r'''            std::fprintf(stderr,"confirm %ld %d %d\n",
                (block-in.start_sym)/(channels*kWalshLen),delay,int(refinedBest.second==initial));
            auto merged=cache;''')
    h.write_text(s)
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),"use_predict=*arm=='1';",'use_predict=std::getenv("COUNT479")!=nullptr;'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iconfirm479','-DM110D_WALSH_FING_THR=2.0',
                    'confirm479/bench.cpp','-o','confirm479/probe'],check=True)

def test(t):
    n,seed,fade,mode,snr=t
    def arm(env):return run(n,env,'confirm479/probe',seed,fade,mode,snr)
    a=arm({})
    # Only try a new decode if the first preamble pass had a changed proposal.
    if a[1]!='M' or not any(l.startswith('phase ') and l.split()[2]=='17' and l.split()[1]!='17'
                            for l in a[-1]):
        return [t,a[1]*3,None]
    b=arm({'COUNT479':'1','SHADOW479':'1'})
    dis={int(l.split()[1]) for l in b[-1] if l.startswith('word ') and int(l.split()[4])}
    ok={int(l.split()[1]) for l in b[-1] if l.startswith('confirm ') and l.split()[2:]==['0','1']}
    # Branch on disagreement and proposal identity only, never on error count.
    accepted=dis.issubset(ok)
    return [t,a[1]+b[1]+(b[1] if accepted else 'M'),[len(dis),len(ok),b[4]]]

if __name__=='__main__':
    build()
    jobs=[(n,4793058,4791001,'single',-1) for n in [4794008,4795009,4795012,*range(4795201,4795213)]]
    jobs.extend((n,n,n,m,-3) for n in range(4795301,4795305) for m in ('single','dual','null'))
    with ThreadPoolExecutor(3) as pool:
        for r in pool.map(test,jobs):print(json.dumps(r),flush=True)
