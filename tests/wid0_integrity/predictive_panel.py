# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after generate.py in isolated build dir. Linux. Raw logs outside Git."""
from override_trace import held,Path,sub,shutil,subprocess,json,concurrent
from itertools import product
import os
root=Path('predictive')
timers=r'''
#include <time.h>
#include <sys/resource.h>
inline long long stamp(clockid_t clock=CLOCK_THREAD_CPUTIME_ID){
    timespec t{};clock_gettime(clock,&t);return 1000000000LL*t.tv_sec+t.tv_nsec;
}
inline bool use_predict;
inline long long recovery_ns,predict_ns;
inline int recoveries,changes,blocked;
struct RecoveryTimer {
    long long start=stamp();
    RecoveryTimer(){++recoveries;}
    ~RecoveryTimer(){recovery_ns+=stamp()-start;}
};
'''
def build():
    shutil.copytree('scratch',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    for start,end in [('        std::fprintf(stderr,"B");','        // Use the first codeword'),('        std::fprintf(stderr,"F");','        for (int n = 0; n < nbits; ++n)')]:
        i=s.index(start);s=s[:i]+s[s.index(end,i):]
    s=sub(s,'constexpr int channels = 40;', 'RecoveryTimer timer; constexpr int channels = 40;')
    s=sub(s,'std::vector<int> result(channels);',held.split('    bool triple=')[0]+r'''
    if(best.second!=initial){
        changes++;
        if(use_predict){
            auto start=stamp();
            double cv=predict(best.second)-predict(initial);
            predict_ns+=stamp()-start;
            if(cv<=0){blocked++;return original;}
        }
    }
    std::vector<int> result(channels);''')
    h.write_text(s)
    b=root/'bench.cpp'
    s=timers+sub(b.read_text(),'argc!=6','argc!=12')
    s=s[:s.index('    cfg.paths=')]+r'''
    cfg.paths={{0,0,0.5,0},{std::stod(argv[6]),std::stod(argv[7]),0.5,0}};
    cfg.bp_lo_hz=std::stod(argv[8]);cfg.bp_hi_hz=std::stod(argv[9]);
    std::string mode=argv[10];
    if(mode=="single")cfg.paths.resize(1);
    appe::Stats stats;
    auto audio=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
    if(mode=="null"){
        appe::Rng noise(seed,1);
        for(double &v:audio)v=std::sqrt(stats.noise_var)*noise.normal();
        appe::run_biquads(appe::audio_filter(cfg,kSampleRate),audio);
    }
    for(const char* arm=argv[11];*arm;++arm){
        use_predict=*arm=='1';
        recoveries=changes=blocked=0; recovery_ns=predict_ns=0;
        auto w=stamp(CLOCK_MONOTONIC),c=stamp();
        auto r=AppDRx(RxOptions{}).run(audio,kSampleRate);
        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;
        bool id=r.wid.waveform==0 && r.wid.checksum_ok && r.wid.interleaver==kLongInterleaver;
        rusage u{};getrusage(RUSAGE_SELF,&u);
        std::printf("%c %d %d %d %ld %d %d %d %d %lld %lld %lld %lld %ld ",*arm,r.acquired,id,r.eom,r.eom_bit,r.blocks_decoded,recoveries,changes,blocked,cpu,wall,recovery_ns,predict_ns,u.ru_maxrss);
        for(unsigned char b:r.bytes)std::printf("%02x",b);
        std::puts("");
    }
}
'''
    b.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ipredictive','-DM110D_WALSH_FING_THR=2.0',str(b),'-o',str(root/'check')],check=True)
def jobs():
    seed=4700000
    for mode,n,snr in [('dual',32,-3),('dual',4,8),('single',32,-3),('null',16,-3)]:
        for lo,hi in [(300,2700),(450,2550),(300,2350)]:
            for delay,power in (product([0.5,1,2],[-6,0,6]) if mode=='dual' else [(1,0)]):
                for i in range(n):
                    seed+=1
                    k=1 if i%2==0 else -1
                    yield [seed,snr,k*75,k*20,delay,power,lo,hi,mode,'01' if i%4 in (0,3) else '10']
def run(t):
    seed,n,h,p,delay,power,lo,hi,mode,order=t
    args=[seed,'short',n,h,p,delay,power,lo,hi,mode,order]
    r=subprocess.run(['predictive/check',*map(str,args)],capture_output=True,text=True,check=True,timeout=180)
    truth,*rows=r.stdout.splitlines()
    assert ''.join(x[0] for x in rows)==order
    results=[]
    for row in sorted(rows):
        *fields,got=row.split(' ')
        arm,acq,ident,eom,end,blocks,calls,changes,blocked,cpu,wall,rec,extra,rss=map(int,fields)
        status='M' if not eom else 'E' if mode!='null' and ident and end==len(truth)*4 and got==truth else 'W'
        assert 0<=blocked<=changes<=calls and 0<=extra<=rec<=cpu
        results.append([status,acq,ident,eom,end,blocks,calls,changes,blocked,cpu,wall,rec,extra,rss,got])
    a,b=results
    assert a[1:3]==b[1:3] and not a[8] and not a[12]
    if not b[8]:assert a[:8]==b[:8] and a[-1]==b[-1]
    return [t,results]
if __name__=='__main__':
    build()
    tasks=list(jobs())
    assert len(set(t[0] for t in tasks))==len(tasks)==1116
    for seed,h,expect in [(4680014,-75,'ME'),(4680022,75,'WE'),(4680048,75,None)]:
        _,r=run([seed,-3,h,20 if h>0 else -20,1,0,300,2700,'single' if seed==4680022 else 'dual','01'])
        if expect:assert ''.join(x[0] for x in r)==expect
        print(seed,[x[:9] for x in r],flush=True)
    out=Path('predictive.jsonl')
    old=list(map(json.loads,out.open())) if out.exists() else []
    assert [row[0] for row in old]==tasks[:len(old)]
    with concurrent.futures.ThreadPoolExecutor(7) as pool,out.open('a') as f:
        for row in pool.map(run,tasks[len(old):]):
            print(json.dumps(row),file=f,flush=True)
