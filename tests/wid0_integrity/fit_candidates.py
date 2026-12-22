# SPDX-License-Identifier: GPL-3.0-or-later
"""Scratch-only SHORT candidate generator. Run after generate.py in build dir."""
from rescore import sub,Path,shutil,subprocess,json,concurrent
import os

def build():
    root=Path('fit-build')
    shutil.copytree('scratch',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    s=sub(s,'const uint64_t initial = pack(original);',r'''// A separate list from symbol-local two-path fits, without training bits.
    if (std::getenv("FIT_LIST")) {
        std::vector<double> soft(2*channels);
        for(int symbol=0;symbol<channels;++symbol){
            double m[4]{};
            for(int d=0;d<4;++d){
                const auto& u=bank[symbol][d][0];
                const auto& v=bank[symbol][d][1];
                const int left=symbol*kWalshLen*in.sps-first+std::max(0,delay);
                const int right=(symbol+1)*kWalshLen*in.sps-first+std::min(0,delay);
                const int lo=std::max({0,(left+stride-1)/stride,u.start,v.start});
                const int hi=std::min({count,right/stride,u.start+int(u.samples.size()),v.start+int(v.samples.size())});
                double uu=0,vv=0;
                cplx uv{};
                std::vector<cplx> uy(alignments),vy(alignments);
                for(int k=lo;k<hi;++k){
                    const auto x=u.samples[k-u.start], z=v.samples[k-v.start];
                    uu+=std::norm(x); vv+=std::norm(z); uv+=std::conj(x)*z;
                    for(int j=0;j<alignments;++j){
                        uy[j]+=std::conj(x)*received[j][k];
                        vy[j]+=std::conj(z)*received[j][k];
                    }
                }
                const double det=uu*vv-std::norm(uv);
                if(det<=0) continue;
                for(int j=0;j<alignments;++j){
                    const double value=(vv*std::norm(uy[j])+uu*std::norm(vy[j])
                       -2*std::real(std::conj(uy[j])*uv*vy[j]))/det;
                    m[d]=std::max(m[d],value);
                }
            }
            soft[2*symbol]=std::max(m[0],m[1])-std::max(m[2],m[3]);
            soft[2*symbol+1]=std::max(m[0],m[2])-std::max(m[1],m[3]);
        }
        std::vector<double> x(channels),y(channels);
        for(int i=0;i<channels;++i){
            x[i]=soft[(2*i*increment)%(2*channels)];
            y[i]=soft[((2*i+1)*increment)%(2*channels)];
        }
        walsh_visit_paths(x,y,code,[&](const auto& bits){
            auto word=pack(bits);
            ranked.emplace_back(score(word),word);
        });
    }
    const uint64_t initial = pack(original);''')
    # Avoid duplicates crowding out original parents in the eight slots.
    s=sub(s,'constexpr int shortlist = 8;', '''if(std::getenv("FIT_LIST"))
        ranked.erase(std::unique(ranked.begin(),ranked.end()),ranked.end());
    constexpr int shortlist = 8;''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ifit-build','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def case(t):
    seed,snr,hz,ppm=t
    arms=[]
    for exe in ['scratch/b2','fit-build/check']:
        cmd=[exe,str(seed),'short',str(snr),str(hz),str(ppm)]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,check=True,env=dict(os.environ,FIT_LIST='1'))
        truth,info,got=r.stdout.splitlines()
        acq,ident,eom,end,count=map(int,info.split())
        if not arms: ref=truth,acq,ident
        if ref!=(truth,acq,ident):raise ValueError(t)
        errors=sum((x^y).bit_count() for x,y in zip(bytes.fromhex(truth),bytes.fromhex(got)))
        arms.append('M' if not eom else 'E' if ident and end==4*len(truth) and got==truth else 'W'+str(errors))
    return arms
if __name__=='__main__':
    build()
    for row in map(json.loads,Path('position_replication.jsonl').read_text().splitlines()):
        if row[4].startswith('W'): print(row[:4],case(row[:4]),flush=True)
