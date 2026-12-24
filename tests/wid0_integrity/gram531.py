# SPDX-License-Identifier: GPL-3.0-or-later
"""Test segment inner products for the added refined parents only.
Read cached grids and rank files, never labels. Do not modify the receiver."""
from native531 import dest, root
from pathlib import Path
import numpy as np
import json, subprocess

kernel = r'''
    // Precompute the complex inner products needed by the segment fit.
    struct Gram {
        double aa=0, bb=0;
        cplx ab{};
        std::array<cplx,3> ay{},by{};
    };
    struct Window {
        std::vector<int> active;
        std::vector<Gram> table;
    };
    std::vector<Window> cache;
    auto sample=[](const ChipGroup& g,int k){
        int i=k-g.start;
        return i<0 || i>=int(g.samples.size()) ? cplx{} : g.samples[i];
    };
    for(int l=0;l<count;l+=step){
        Window win;
        for(int i=0;i<channels;i++){
            bool present=false;
            for(auto& pair:bank[i])for(auto& g:pair)
                if(g.start<l+step && g.start+int(g.samples.size())>l)present=true;
            if(present)win.active.push_back(i);
        }
        // Upper triangle in symbol order, including the self term.
        for(int i:win.active)for(int j:win.active)if(i<=j){
            for(int d=0;d<4;d++)for(int e=0;e<(i==j?1:4);e++){
                Gram u;
                const auto& v=bank[i][d];
                const auto& w=bank[j][e];
                for(int k=l;k<l+step;k++){
                    cplx a=sample(v[0],k),b=sample(v[1],k);
                    if(i==j){
                        u.aa+=std::norm(a);u.bb+=std::norm(b);
                        u.ab+=std::conj(a)*b;
                        for(int h=0;h<3;h++){
                            u.ay[h]+=std::conj(a)*received[h][k];
                            u.by[h]+=std::conj(b)*received[h][k];
                        }
                    }else{
                        cplx c=sample(w[0],k),f=sample(w[1],k);
                        u.aa+=2*std::real(std::conj(a)*c);
                        u.bb+=2*std::real(std::conj(b)*f);
                        u.ab+=std::conj(a)*f+std::conj(c)*b;
                    }
                }
                win.table.push_back(u);
            }
        }
        cache.push_back(std::move(win));
    }
    auto fast=[&](uint64_t word){
        ENCODE531
        std::array<int,40> digits{};
        for(int i=0;i<40;i++)digits[i]=2*interleaved[2*i]+interleaved[2*i+1];
        double sums[3]{};
        for(auto& win:cache){
            Gram u;
            int base=0;
            for(int i:win.active)for(int j:win.active)if(i<=j){
                int slot=i==j ? digits[i] : 4*digits[i]+digits[j];
                const Gram& p=win.table[base+slot];
                u.aa+=p.aa;u.bb+=p.bb;u.ab+=p.ab;
                if(i==j)for(int h=0;h<3;h++){u.ay[h]+=p.ay[h];u.by[h]+=p.by[h];}
                base+=i==j?4:16;
            }
            double det=u.aa*u.bb-std::norm(u.ab);
            if(det<=1e-12)std::abort();
            for(int h=0;h<3;h++)
                sums[h]+=(u.bb*std::norm(u.ay[h])+u.aa*std::norm(u.by[h])
                    -2*std::real(std::conj(u.ay[h])*u.ab*u.by[h]))/det;
        }
        double best=0;
        for(int h=0;h<3;h++)best=std::max(best,sums[h]/energy[h]);
        return best;
    };
'''

fixture = r'''
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <complex>
#include <cstdint>
#include <cstdlib>
#include <ctime>
using cplx=std::complex<double>;
CODE531
long long stamp(){
    timespec t{};clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return 1000000000LL*t.tv_sec+t.tv_nsec;
}
int main(int argc,char** argv){
    auto fp=std::fopen(argv[1],"rb");
    auto read=[&](){double x;if(std::fread(&x,8,1,fp)!=1)std::abort();return x;};
    auto complexRead=[&](){double a=read();return cplx(a,read());};
    for(int i=0;i<4;i++)read();
    int count=int(read());
    for(int i=5;i<127;i++)read();
    constexpr int channels=40,alignments=3,step=96,increment=11;
    if(count%step || count<=0)std::abort();
    auto code=ConvCode::make(false);
    std::vector<std::vector<cplx>> received(3);
    std::vector<double> energy(3);
    for(int i=0;i<3;i++)for(int k=0;k<count;k++){
        auto y=complexRead();received[i].push_back(y);energy[i]+=std::norm(y);
    }
    struct ChipGroup{int start;std::vector<cplx> samples;};
    ChipGroup bank[40][4][2];
    for(auto& i:bank)for(auto& d:i)for(auto& g:d){
        g.start=int(read());int n=int(read());
        for(int k=0;k<n;k++)g.samples.push_back(complexRead());
    }
    if(std::fgetc(fp)!=EOF)std::abort();
    std::fclose(fp);
    std::vector<uint64_t> words;
    uint64_t w;
    while(std::fread(&w,sizeof(w),1,stdin)==1)words.push_back(w);
    if(words.empty())std::abort();
    ORIGINAL531
    std::vector<double> slow(words.size()),quick(words.size());
    auto run=[&](auto& f,auto& out){
        auto begin=stamp();
        for(size_t j=0;j<words.size();j++)out[j]=f(words[j]);
        return stamp()-begin;
    };
    long long ordinary=0;
    if(argc==2)ordinary=run(score,slow);
    auto t0=stamp();
    CACHE531
    auto setup=stamp()-t0, fastTime=run(fast,quick);
    if(argc!=2)ordinary=run(score,slow);
    size_t bytes=0;
    for(auto& w:cache)bytes+=w.table.capacity()*sizeof(Gram)+w.active.capacity()*sizeof(int);
    double maximum=0;
    for(size_t j=0;j<words.size();j++){
        if(!std::isfinite(quick[j]))std::abort();
        maximum=std::max(maximum,std::abs(slow[j]-quick[j]));
    }
    std::fprintf(stderr,"%lld %lld %lld %zu %.17g\n",ordinary,setup,fastTime,bytes,maximum);
    std::fwrite(quick.data(),sizeof(double),quick.size(),stdout);
}
'''


def build():
    rx = (root/'m110d/appd_rx.h').read_text()
    code = rx[rx.index('struct ConvCode {'):rx.index('// Undo repetition')]
    w = (root/'m110d/appd_walsh.h').read_text()
    original = w[w.index('    std::vector<cplx> a(count)'):w.index('    auto pack =')]
    encoder = original[original.index('        std::array<int, channels * 2>'):original.index('        std::fill(a.begin()')]
    src = fixture.replace('CODE531',code).replace('ORIGINAL531',original).replace(
        'CACHE531',kernel.replace('ENCODE531',encoder))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-x','c++','-',
                    '-o',dest/'gram'],input=src,text=True,check=True)


def run():
    build()
    costs = []
    total = 0
    for group in ('check','fresh'):
        for path in sorted((dest/group).glob('[0-9]'*7)):
            row = json.loads(path.read_text())
            folder = root/path.name
            for i in row['blocks']:
                wide,native = [np.fromfile(folder/f'bank.{kind}.{i}').reshape(-1,2)[2:]
                               for kind in ('wide','native')]
                added = wide[~np.isin(wide[:,0],native[:,0])]
                words = added[:,0].astype(np.uint64)
                assert len(np.unique(words))==len(words)
                args = [dest/'gram',folder/f'stock.{i}']
                if len(costs)%2:
                    args.append('reverse')
                proc = subprocess.run(args,input=words.tobytes(),capture_output=True,check=True)
                q = np.frombuffer(proc.stdout)
                np.testing.assert_allclose(q,added[:,1],rtol=0,atol=1e-10)
                assert q.argmax()==0
                best = max((native[0,1],native[0,0]),(q[0],added[0,0]))
                assert best[1]==wide[0,0]
                cost = np.fromstring(proc.stderr.decode(),sep=' ')
                assert len(cost)==5 and cost[4]<1e-10
                costs.append(cost)
                total += len(words)
                print(path.name,i,len(words),cost,flush=True)
    a = np.array(costs)
    print(len(a),total,'median ms slow setup fast',np.median(a[:,:3],axis=0)/1e6,
          'combined',np.median(a[:,1:3].sum(1))/1e6,
          'aggregate speed ratio',a[:,0].sum()/a[:,1:3].sum(),
          'max bytes and error',a[:,3:].max(0))


if __name__=='__main__':
    run()
