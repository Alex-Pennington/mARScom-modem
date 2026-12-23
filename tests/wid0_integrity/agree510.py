# SPDX-License-Identifier: GPL-3.0-or-later
"""Test a direct path after stock EOM, full payload blocks only.
Nonweak, alternate wins, first and refined disagree, zero delay.
Require unique identical winners under both radii and both timing
aggregations. No quality ceiling. Reject any new wrong, increased errors,
exact loss or null acceptance. Require fresh independent exact gain."""
from defer479 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture,bits
from fadecheck479 import src

probe=r'''
                if(alignments!=3)std::abort();
                const int skip=(guard+stride-1)/stride,width=kWalshLen*in.sps/stride;
                std::vector<double> aa(count+1);
                std::vector<cplx> xy(count+1);
                std::array<uint64_t,4> win{};
                std::array<int,4> ties{};
                std::array<double,4> peak;peak.fill(-1e20);
                for(auto item:merged){
                    auto w=item.first;score(w);
                    for(int k=0;k<count;k++)aa[k+1]=aa[k]+std::norm(a[k]);
                    std::array<double,4> sc{};
                    for(int j=0;j<3;j++){
                        for(int k=0;k<count;k++)xy[k+1]=xy[k]+std::conj(a[k])*received[j][k];
                        for(int m=0;m<2;m++){
                            int radius=m?12:4;
                            double sum=0;
                            for(int i=0;i<40;i++){
                                int lo=i*width-skip,hi=lo+width;
                                int p=std::max(0,lo),q=std::min(count,hi);
                                int l=std::max(0,lo-radius*width),r=std::min(count,hi+radius*width);
                                int u=std::max(l,lo-guard/stride),v=std::min(r,hi+guard/stride);
                                double den=aa[u]-aa[l]+aa[r]-aa[v];
                                if(den<=1e-12)std::abort();
                                auto g=(xy[u]-xy[l]+xy[r]-xy[v])/den;
                                sum+=2*std::real(std::conj(g)*(xy[q]-xy[p]))-std::norm(g)*(aa[q]-aa[p]);
                            }
                            double z=sum/(energy[j]+1e-12);
                            if(j==1)sc[2*m]=z;
                            sc[2*m+1]+=z/3;
                        }
                    }
                    if(std::abs(sc[0]-item.second)>1e-10)std::abort();
                    for(int j=0;j<4;j++){
                        if(sc[j]>peak[j]){peak[j]=sc[j];ties[j]=1;win[j]=w;}
                        else if(sc[j]==peak[j])ties[j]++;
                    }
                }
                bool change=win[0]!=initial;
                for(int j=0;j<4;j++)change&=ties[j]==1 && win[j]==win[0];
                std::fprintf(stderr,"agree %ld %d %llu",(block-in.start_sym)/(channels*kWalshLen),
                    int(change),(unsigned long long)initial);
                for(auto w:win)std::fprintf(stderr," %llu",(unsigned long long)w);
                std::fprintf(stderr,"\n");
'''

def build():
    root=Path('agree510')
    shutil.copytree('defer479',root)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    i=s.index('                if(delay)std::abort();',s.index('auto merged=cache;'))
    j=s.index('            auto augmented=',i)
    s=s[:i]+probe+'            }\n'+s[j:]
    h.write_text(sub(s,'if(v!=refined && bq<0.32 && alt_wins){','if(v!=refined && alt_wins){'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iagree510','-DM110D_WALSH_FING_THR=2.0',
                    'agree510/bench.cpp','-o','agree510/probe'],check=True)

def test(t):
    seed,fade,n,mode,snr=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith(('479','510'))}
        env.update(FADE479=str(fade),NOISE479=str(n))
        if shadow:env['SHADOW479']='1'
        p=subprocess.run(['agree510/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700',mode,'0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        return a[1:6],a[-1],[list(map(int,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith('agree ')],int(a[9]),{int(l.split()[1]):float(l.split()[2]) for l in p.stderr.splitlines() if l.startswith('word ')}
    a=arm(False)
    hdr,data,rows,cpu,quality=arm(True)
    assert a[4]==quality and a[:2]==(hdr,data) and not a[2]
    ref=''.join(format(int(c,16),'04b') for c in fixture(seed))
    obs=''.join(format(int(c,16),'04b') for c in data)
    eom=int(hdr[3])
    def label(v):return 'M' if hdr[2]=='0' else 'E' if mode!='null' and hdr[1]=='1' and eom==len(ref) and v==ref else 'W'
    def errors(v):return sum(x!=y for x,y in zip(v,ref)) if mode!='null' and len(v)==len(ref) else None
    out=obs
    detail=[]
    if hdr[1:3]==['1','1'] and eom==len(obs):
        for idx,change,*words in rows:
            l=idx*40
            if l<0 or l+40>eom:continue
            assert bits(words[0])==obs[l:l+40]
            if change:out=out[:l]+bits(words[1])+out[l+40:]
            detail.append([idx,quality[idx],change,[sum(x!=y for x,y in zip(bits(w),ref[l:l+40])) for w in words]])
    return [t,label(obs)+label(out),errors(obs),errors(out),eom,len(rows),detail,a[3],cpu]

def fresh():
    s=src.replace('4791001','5106103').replace('5100001','5109001').replace('5100128','5109128')
    Path('agreeprofile.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Iagree510','agreeprofile.cpp','-o','agreeprofile'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['./agreeprofile'],text=True).splitlines()]
    seeds=[s for s in range(5110001,5111001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(s,fades[i],5111001+i,'single',snr) for i,s in enumerate(seeds) for snr in (8,-1)]+[
        (s,s,s,m,-3) for s in (5111101,5111102) for m in ('dual','null')]

def panel(jobs):
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)

if __name__=='__main__':
    build()
    panel([(5107032,5106103,5108001,'single',8),(5107189,5106089,5108004,'single',8),
           (5107106,5106020,5108002,'single',-1),(5101136,5100111,5106204,'single',-1),
           (4790011,4790011,4790011,'single',-1),(4793197,4790011,4790011,'single',-1)])
