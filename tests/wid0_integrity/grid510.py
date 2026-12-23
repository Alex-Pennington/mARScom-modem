# SPDX-License-Identifier: GPL-3.0-or-later
"""Private single-path diagnostic after cross510.build(). No decisions
changed. Capture the exact native sample grids, sparse templates, dibits
and scores. Last row is separately labeled truth, never part of search.
Run in private scratch only. Cache is local native-endian synthetic data."""
from cross510 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,cases,test,os
import numpy as np

trace=r'''
                int id=(block-in.start_sym)/(channels*kWalshLen);
                if(alignments!=3 || size_t((id+1)*40)>audit_bits.size())std::abort();
                std::string path="grid510/private/"+std::to_string(id)+"-"+
                    std::getenv("FADE479")+"-"+std::getenv("NOISE479")+"-"+std::getenv("CASE510");
                FILE* out=std::fopen(path.c_str(),"wbx");
                if(!out)std::abort();
                auto emit=[&](const auto& v){
                    if(std::fwrite(v.data(),sizeof(v[0]),v.size(),out)!=v.size())std::abort();
                };
                emit(std::array<int,6>{count,skip,width,guard/stride,int(merged.size()),id});
                for(auto& grid:received)emit(grid);
                std::vector<cplx> clean(count);
                std::vector<double> power(count);
                for(int k=0;k<count;k++){
                    auto get=[&](){return in.sample(block+(skip+k)*stride/(in.sps*in.clock_ratio),timing);};
                    if(std::abs(get()-obs[k])>1e-12)std::abort();
                    use_clean=true;clean[k]=get();use_clean=false;
                    power[k]=std::norm(appe::trace_gain.at(std::lround(trace_n)));
                }
                emit(clean);emit(power);
                for(auto& sym:bank)for(auto& cell:sym){
                    auto& p=cell[0];
                    emit(std::array<int,2>{p.start,int(p.samples.size())});
                    emit(p.samples);
                }
                uint64_t ref=0;
                for(int k=0;k<40;k++)ref|=uint64_t(audit_bits.at(id*40+(k+6)%40))<<k;
                auto save=[&](uint64_t w,double v){
                    score(w);
                    emit(digits);
                    emit(std::array<double,3>{v,double(__builtin_popcountll(w^ref)),double(w==initial)});
                };
                for(auto item:merged)save(item.first,item.second);
                save(ref,predict(ref,4));
                if(std::fclose(out))std::abort();
                std::fprintf(stderr,"extra %d %zu\n",id,merged.size());
'''

def build():
    root=Path('grid510')
    shutil.copytree('cross510',root)
    (root/'private').mkdir(mode=0o700)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    i=s.index('                std::vector<cplx> shared(count)')
    j=s.index('            auto augmented=',i)
    s=s[:i]+trace+'            }\n'+s[j:]
    s=sub(s,'    auto score = [&](uint64_t word) {','    std::array<unsigned char,40> digits{};\n    auto score = [&](uint64_t word) {')
    s=sub(s,'            const auto& direct = bank[i][d][0];','            digits[i]=d;\n            const auto& direct = bank[i][d][0];')
    h.write_text(s)
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'    cfg.seed=seed;', '    setenv("CASE510",(std::string(argv[1])+"-"+argv[3]).c_str(),1);\n    cfg.seed=seed;'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Igrid510','-DM110D_WALSH_FING_THR=2.0',
                    'grid510/bench.cpp','-o','grid510/probe'],check=True)

def capture(t):
    return test(t,'grid510/probe')

class Grid:
    def __init__(self,t,id):
        seed,fade,n,snr=t[:4]
        self.key=(seed,fade,n,snr,id)
        with open(f'grid510/private/{id}-{fade}-{n}-{seed}-{snr}','rb') as f:
            def read(fmt,size):return np.fromfile(f,fmt,size)
            count,skip,w,g,N,idx=map(int,read('i4',6))
            assert idx==id
            self.y=read('c16',4*count).reshape(4,count)
            self.power=read('f8',count)
            self.bank=[]
            for i in range(40):
                parts=[]
                for d in range(4):
                    k,m=map(int,read('i4',2))
                    parts.append(read('c16',m))
                self.bank.append((slice(k,k+m),np.stack(parts)))
            r=read([('d','u1',40),('s','f8'),('err','f8'),('ini','f8')],N+1)
            assert not f.read() and len(r)==N+1 and r[-1]['err']==0
        self.N=N
        self.d=r['d']
        self.errors=r['err'].astype(int)
        self.ini=np.flatnonzero(r['ini'][:-1]).item()
        self.energy=np.sum(abs(self.y)**2,axis=1)
        self.w,self.g,self.skip,self.count=w,g,skip,count
        self.lo=np.arange(40)*w-skip
        self.hi=self.lo+w
        self.stats=self.compute()
        assert np.max(abs(self.scores(4,1,1)-r['s']))<1e-10

    def compute(self):
        # Sums on whole symbols and their leading/trailing guards.
        edges=np.unique(np.clip(np.r_[self.lo,self.hi,self.lo-self.g,self.hi+self.g],0,self.count))
        self.edges=edges
        result=[]
        for j in range(0,len(self.d),96):
            d=self.d[j:j+96]
            a=np.zeros((len(d),self.count),complex)
            for i,(sl,bank) in enumerate(self.bank):a[:,sl]+=bank[d[:,i]]
            def sums(z):
                u=np.add.reduceat(z,edges[:-1],axis=1)
                return np.pad(np.cumsum(u,axis=1),((0,0),(1,0)))
            result.append(np.stack([sums(abs(a)**2)]+[sums(a.conj()*y) for y in self.y]))
        return np.concatenate(result,axis=1)

    def parts(self,r):
        def at(x):return self.stats[:,:,np.searchsorted(self.edges,np.clip(x,0,self.count))]
        return at(self.lo-self.g)-at(self.lo-r*self.w)+at(self.hi+r*self.w)-at(self.hi+self.g),at(self.hi)-at(self.lo)

    def terms(self,r,train,evaluate):
        tr,ev=self.parts(r)
        gain=tr[train+1]/tr[0].real
        return (2*(gain.conj()*ev[evaluate+1]).real-abs(gain)**2*ev[0].real)/self.energy[min(evaluate,2) if evaluate!=3 else 1]

    def scores(self,*args):return self.terms(*args).sum(1)

    def summary(self,s):
        order=np.argsort(-s[:-1])
        rivals=order[self.errors[order]>0]
        i=rivals[0]
        return [int(np.sum(s[rivals]>s[-1])),int(self.errors[order[0]]),int(self.errors[i]),round(float(s[i]-s[-1]),9)]

def report(t,id):
    z=Grid(t,id)
    grids=[z.scores(12,j,j) for j in range(3)]
    grids.append(np.mean(grids,axis=0))
    rival=np.argmax(np.where(z.errors>0,grids[1],-np.inf))
    def describe(v):return z.summary(v)+[bool(np.argmax(np.where(z.errors>0,v,-np.inf))==rival),round(float(v[rival]-v[-1]),9)]
    print(z.key,z.N,'timing',[describe(v) for v in grids],flush=True)
    if t==cases[0]:
        for train,evaluate in [(1,1),(3,1),(1,3),(3,3)]:
            terms=z.terms(12,train,evaluate)
            diff=terms[rival]-terms[-1]
            print('noise',id,train,evaluate,describe(terms.sum(1)),
                  'extremes',[(int(i),round(float(diff[i]),7)) for i in np.argsort(-abs(diff))[:5]],flush=True)

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for t,r in zip(cases,pool.map(capture,cases)):
            assert len(r['extra'])==1+t[4] and r['errors']==(47 if t==cases[0] else 0) and int(r['endpoint'])==360
            for id,_ in r['extra']:report(t,id)
