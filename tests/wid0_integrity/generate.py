# SPDX-License-Identifier: GPL-3.0-or-later
"""From a fresh build directory, pass the pinned mARScom-modem root."""
import sys, subprocess as sp, json, pathlib, shutil, concurrent.futures
P=pathlib.Path
tmp=P('scratch')
out=P('inputs')
def change(s,a,b):
    if s.count(a)!=1: raise ValueError(a)
    return s.replace(a,b)

def build(src):
    tmp.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    t=src/'third_party/m110-modem/src'
    for sub in ('channel','m110d'):
        (tmp/sub).mkdir(exist_ok=True)
        for f in (t/sub).glob('*.h'): shutil.copy(f,tmp/sub)
    f=tmp/'m110d/appd_walsh.h'
    s=change(f.read_text(),'std::vector<int> v = viterbi_tb(s1, s2, code);',r'''std::vector<int> v = viterbi_tb(s1, s2, code);
        std::fprintf(stderr,"B");
        for (int u=0;u<ip->input_bits;u++) std::fprintf(stderr," %a %a",s1[u],s2[u]);
        std::fprintf(stderr,"\nV");
        for (int x:v) std::fprintf(stderr,"%d",x);
        std::fprintf(stderr,"\n");''')
    s=change(s,'v = std::move(refined);',r'''v = std::move(refined);
        std::fprintf(stderr,"F");
        for (int x:v) std::fprintf(stderr,"%d",x);
        std::fprintf(stderr,"\n");''')
    f.write_text(s)
    s=(t.parent/'test/110d/wid0_ber_fixture.cpp').read_text().split('int main(')[0]
    s=change(s,'#include "io/wav_file.h"','').replace('m110a::sample_t','double')
    for name in ('kPreambleFrames','kLongInterleaver'):
        s=change(s,'constexpr int '+name,'int '+name)
    s+=r'''
int main(int argc, char **argv) {
    if (argc!=6) return 2;
    int seed=std::stoi(argv[1]);
    bool small=std::string(argv[2])=="short";
    if (small) {kPreambleFrames=3; kLongInterleaver=1;}
    appe::Rng rng(seed,13);
    int size=small ? 12+int(rng.uniform()*49) : 120;
    std::string payload;
    while (int(payload.size())<size) payload+=char(32+int(rng.uniform()*95));
    for(unsigned char b:payload) std::printf("%02x",b);
    std::puts("");
    appe::Config cfg;
    cfg.seed=seed; cfg.snr_db=std::stod(argv[3]);
    cfg.foff_hz=std::stod(argv[4]); cfg.ppm=std::stod(argv[5]);
    cfg.paths={{0,0,0.5,0},{1,0,0.5,0}};
    cfg.bp_lo_hz=300; cfg.bp_hi_hz=2700;
    appe::Stats stats;
    auto audio=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
    auto r=AppDRx(RxOptions{}).run(audio,kSampleRate);
    bool id=r.wid.waveform==0 && r.wid.checksum_ok && r.wid.interleaver==kLongInterleaver;
    std::printf("%d %d %d %ld %d\n",r.acquired,id,r.eom,r.eom_bit,r.blocks_decoded);
    for(unsigned char b:r.bytes) std::printf("%02x",b);
    std::puts("");
}
'''
    (tmp/'bench.cpp').write_text(s)
    for arm in [4,2]:
        sp.run(['g++','-O2','-std=c++17','-pthread','-Iscratch','-DM110D_WALSH_FING_THR=%d.0'%arm,'scratch/bench.cpp','-o','scratch/b%d'%arm],check=True)

cells=[(0,0,-3),(75,0,-3),(-75,0,-3),(0,20,-3),(0,-20,-3),(75,20,-3),(-75,-20,-3),(0,0,8)]
def jobs():
    yield ('smoke',4540999,'short',7)
    for seed in range(4540001,4540025):
        for mode in ['short','long']:
            for i in range(8):yield ('%s-%d-%d'%(mode,i,seed),seed,mode,i)
def run(job):
    name,seed,mode,i=job
    path=out/(name+'.json')
    if path.exists():
        old=json.loads(path.read_text())
        if not (old['task']==name and old['seed']==seed and len(old['arms'])==2): raise ValueError(name)
        return
    hz,ppm,snr=cells[i]
    data=dict(task=name,seed=seed,mode=mode,hz=hz,ppm=ppm,snr=snr,arms=[])
    for arm in [4,2]:
        p=sp.run(['scratch/b%d'%arm,str(seed),mode,str(snr),str(hz),str(ppm)],capture_output=True,check=True,timeout=120,text=True)
        truth,info,decoded=p.stdout.splitlines()
        acquired,ident,eom,end,count=map(int,info.split())
        if data.setdefault('truth',truth)!=truth: raise ValueError('unmatched truth')
        lines=p.stderr.splitlines()
        blocks=[]
        # A weak final block can remain pending, or be discarded before refinement.
        for j in range(count):
            b,v,f=lines[3*j:3*j+3]
            if (b[:2],v[:1],f[:1])!=('B ','V','F'): raise ValueError(name)
            blocks.append([b[2:],v[1:],f[1:]])
        data['arms'].append(dict(factor=arm,blocks=blocks,native=dict(acquired=acquired,id=ident,eom=eom,eom_bit=end,decoded=decoded)))
    path.with_suffix('.tmp').write_text(json.dumps(data,separators=(',',':'))+'\n')
    path.with_suffix('.tmp').replace(path)

if __name__=='__main__':
    build(P(sys.argv[1]))
    run(next(jobs()))
    print('smoke',flush=True)
    if '--panel' in sys.argv:
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            for i,_ in enumerate(pool.map(run,jobs())):
                if i%24==0: print(i,flush=True)
