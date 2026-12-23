# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed stock endpoint. On the adjacent511 probe set, take the unique
lag512 winner. No reference in the scoring input. Reject every loss,
increase in errors or null accept. Require a gain on a disjoint fade."""
from adjacent511 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture,bits,src
from lag512 import np,infer,filters
from types import SimpleNamespace
import tempfile,time

def build():
    root=Path('replay512')
    shutil.copytree('adjacent511',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'    auto score = [&](uint64_t word) {',
          '    std::array<unsigned char,40> digits{}; auto score = [&](uint64_t word) {')
    s=sub(s,'            const auto& direct = bank[i][d][0];','            digits[i]=d; const auto& direct = bank[i][d][0];')
    s=sub(s,'                split_vote=0;','''                split_vote=0;
                std::string path=std::string(std::getenv("DIR512"))+"/"+
                    std::to_string((block-in.start_sym)/(channels*kWalshLen));
                FILE* out=std::fopen(path.c_str(),"wbx");
                if(!out)std::abort();
                auto emit=[&](const auto& v){
                    if(std::fwrite(v.data(),sizeof(v[0]),v.size(),out)!=v.size())std::abort();
                };
                emit(std::array<int,5>{count,skip,width,guard/stride,int(merged.size())});
                emit(received[1]);
                for(auto& sym:bank)for(auto& cell:sym){
                    auto& p=cell[0];
                    emit(std::array<int,2>{p.start,int(p.samples.size())});
                    emit(p.samples);
                }
                for(auto item:merged){
                    score(item.first);
                    emit(std::array<uint64_t,1>{item.first});
                    emit(digits);
                }
                if(std::fclose(out))std::abort();''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ireplay512','-DM110D_WALSH_FING_THR=2.0',
                    'replay512/bench.cpp','-o','replay512/probe'],check=True)

def read_candidates(path):
    with open(path,'rb') as f:
        def read(fmt,n):return np.fromfile(f,fmt,n)
        c,skip,w,g,N=map(int,read('i4',5))
        y=read('c16',c)
        bank=[]
        for i in range(40):
            parts=[]
            for d in range(4):
                k,m=map(int,read('i4',2))
                parts.append(read('c16',m))
            bank.append((slice(k,k+m),np.stack(parts)))
        r=read([('word','u8'),('d','u1',40)],N)
        assert len(r)==N and not f.read()
    lo=np.arange(40)*w-skip
    # The Grid reader normally appends a reference. A dummy row is
    # discarded by estimated(), so search includes all N real paths.
    z=SimpleNamespace(count=c,skip=skip,w=w,g=g,N=N,lo=lo,hi=lo+w,bank=bank,
                      y=np.stack([np.zeros_like(y),y]),d=np.pad(r['d'],((0,1),(0,0))))
    return z,r

def select(path,W):
    z,r=read_candidates(path)
    k,s,_,_=infer(z,W)
    assert len(s)==z.N
    return float(k),int(r['word'][s.argmax()])

def test(t,W,restricted=False,selector=None,probe='replay512/probe'):
    seed,fade,n,mode,snr=t
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512'))}
    env.update(FADE479=str(fade),NOISE479=str(n))
    def arm():
        p=subprocess.run([probe,str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700',mode,'0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        def rows(tag):return [list(map(int,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith(tag+' ')]
        return (a[1:6],a[-1],[l for l in p.stderr.splitlines() if l.startswith('word ')]),int(a[9]),rows('agree'),rows('window')
    base,cpu,rows,windows=arm()
    assert not rows and not windows
    hdr,data,_=base
    eom=int(hdr[3])
    obs=''.join(format(int(c,16),'04b') for c in data)
    limit=eom//40 if hdr[1:3]==['1','1'] and eom==len(obs) else 0
    old=out=obs
    detail=[]
    with tempfile.TemporaryDirectory(dir='replay512') as d:
        env.update(SHADOW479='1',EXTEND511='1',LIMIT511=str(limit),DIR512=d)
        decoded,cost,rows,windows=arm()
        assert decoded==base and len(rows)==len(list(Path(d).iterdir()))
        assert [r[0] for r in rows]==[r[0] for r in windows]
        changed={r[0] for r in rows if r[1]}
        anchors={i for i,eligible,split in windows if eligible and split and {i+1,i+2}<=changed}
        followers={j for i in anchors for j in (i+1,i+2)}
        start=time.thread_time()
        for i,change,initial,winner,*others in rows:
            l=i*40
            assert 0<=i<limit and obs[l:l+40]==bits(initial)
            if change:old=old[:l]+bits(winner)+old[l+40:]
            if selector is not None:
                k,w=selector(Path(d)/str(i),initial,change,[winner,*others])
            elif not restricted or i in anchors:k,w=select(Path(d)/str(i),W)
            else:k,w=None,winner if i in followers else initial
            out=out[:l]+bits(w)+out[l+40:]
            detail.append((i,k,w!=initial))
        elapsed=time.thread_time()-start
    ref=''.join(format(int(c,16),'04b') for c in fixture(seed))
    def report(v):
        err=sum(a!=b for a,b in zip(v,ref)) if len(v)==len(ref) and mode!='null' else None
        return ['M' if hdr[2]=='0' else 'E' if err==0 and hdr[1]=='1' and eom==len(ref) else 'W',err]
    return [t,eom,report(obs),report(old),report(out),detail,cpu/1e9,cost/1e9,elapsed]

def fresh():
    s=src.replace('4791001','5106103').replace('5100001','5121001').replace('5100128','5121128')
    s=s.replace('6*5120','4*5120').replace('i<40','i<120').replace('e/40','e/120')
    Path('replay512/profile.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Ireplay512','replay512/profile.cpp','-o','replay512/profile'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['replay512/profile'],text=True).splitlines()]
    seeds=[s for s in range(5122001,5123001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(s,fades[i],5123001+i,m,snr) for i,s in enumerate(seeds)
            for m,snr in [('single',8),('single',3),('null',8)]]

def panel(jobs,restricted=False):
    W=filters()[-1]
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(lambda t:test(t,W,restricted),jobs):print(json.dumps(row),flush=True)

def heldout():
    panel([(5107032,5106103,n,'single',8) for n in range(5124001,5124005)]+fresh(),True)

def selected():
    panel([(5107032,5106103,5113003,'single',8),(5107189,5106089,5108004,'single',8),
           (4790011,4790011,4790011,'single',-1),(4793197,4790011,4790011,'single',-1)])

if __name__=='__main__':
    build()
    selected()
