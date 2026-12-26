"""581: mode-blind fixed F7/F8 reference, held F9..14 sign test.
No A/B words, no native mode used to predict sign; metadata only after fit.
Exact legal mode code ambiguity and known-only edge diagnostic, no RX change.
"""
import argparse,itertools,json,os,subprocess
from pathlib import Path
import physical560 as b
import pilotedge577 as p
from eom555 import replace_once

CPP=r'''
void modesign581(const std::vector<cf>& r,const std::vector<FrameRec>& f,long start,int replay) {
    if(f.size()<8)return;
    auto a=f[6],old=f[7];a.probe=probe_seq(-1);old.probe=probe_seq(+1);
    auto h=test577(r,a,old.probe);auto g=fit561(r,old);
    bool prior=h.support&&g.g.size()==13&&std::min({h.priorfit,h.train,h.fixed0,h.fixed1,h.adapt0,h.adapt1,g.fit})>=.4;
    if(g.g.size()!=13)return;
    const auto k=probe_seq(+1);
    for(int j=9;j<=14;++j) {
        long pk=old.pk+long(j-8)*kFrameLen;
        if(2*pk+g.base-4+6<0||2*pk+g.base+4+54>=long(r.size()))continue;
        int base=g.base;double best=-1;cd xy(0);
        // Timing and sign choice ONLY from central training n=23..37.
        // Both arms use the same timing; no free gain fit at target.
        for(int d=-4;d<=4;++d) {
            cd sum(0);double xx=0,yy=0;
            for(int n=23;n<=37;++n) {
                cd x=sample577(n,k,g.g),y(r[size_t(2*pk+g.base+d+n)]);
                sum+=std::conj(x)*y;xx+=std::norm(x);yy+=std::norm(y);
            }
            if(xx<=0||yy<=0)continue;
            double score=std::norm(sum)/(xx*yy);
            if(score>best){best=score;base=g.base+d;xy=sum;}
        }
        if(best<0)continue;
        bool observed=size_t(j)<=f.size();
        bool same=observed&&f[j-1].pk==pk&&!f[j-1].slipped&&std::abs(f[j-1].pbase-base)<=4;
        std::fprintf(stderr,"M581 %ld %d %d %d %d %d %.8g %.8g",start,replay,j,int(observed),int(same),int(prior),g.fit,h.angle);
        for(int arm=0;arm<2;++arm) {
            cd phase=std::polar(1.,arm?double(j-8)*h.angle:0.);
            int sign=(std::conj(phase)*xy).real()>=0?1:-1;
            cd v=phase*double(sign);
            double train=fixed577(r,pk,base,k,g.g,23,37,v);
            double l=fixed577(r,pk,base,k,g.g,6,13,v);
            double rr=fixed577(r,pk,base,k,g.g,47,54,v);
            double wrong0=fixed577(r,pk,base,k,g.g,6,13,-v);
            double wrong1=fixed577(r,pk,base,k,g.g,47,54,-v);
            cd pv=v*std::polar(1.,15.*std::acos(-1.)/180.);
            double phase0=fixed577(r,pk,base,k,g.g,6,13,pv);
            double phase1=fixed577(r,pk,base,k,g.g,47,54,pv);
            std::fprintf(stderr," %d %.8g %.8g %.8g %.8g %.8g %.8g %.8g",sign,train,l,rr,wrong0,wrong1,phase0,phase1);
        }
        std::fprintf(stderr,"\n");
    }
}
'''
MODECPP=r'''
#include "tables.h"
#include <iostream>
using namespace appc;
int main(){
 for(int rr=1;rr<=6;++rr)for(int ii=1;ii<=6;++ii){
   Mode m{Rate(rr),Intlv(ii)};if(!mode_valid(m))continue;
   std::cout<<mode_name(m);
   for(int j=9;j<=14;++j)std::cout<<" "<<probe_sign(m,j);
   std::cout<<"\n";
 }
}
'''

def modes(root,out):
    src=root/'third_party/m110b-appc/src';exe=out/'modes'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O2','-I'+str(src),str(src/'tables.cpp'),'-x','c++','-','-o',str(exe)],input=MODECPP.encode(),check=True)
    result={}
    for l in subprocess.check_output([exe],text=True).splitlines():
        name,*s=l.split();s=tuple(map(int,s));assert len(s)==6;result[name]=s
    # Independent table from native documented codes (bits 001..110)
    names=('3200','4800','6400','8000','9600','12800')
    inter=('US','VS','S','M','L','VL')
    analytic={r+i:tuple(-1 if bit=='1' else 1 for bit in f'{j+1:03b}{k+1:03b}')
              for j,r in enumerate(names) for k,i in enumerate(inter) if j<5 or k==0}
    assert result==analytic;return result

def enumerate_modes(d):
    x=d['6400S'];pairs=list(itertools.combinations(d,2))
    distance=lambda a,b:sum(u!=v for u,v in zip(a,b))
    h={k:sum(distance(d[a],d[b])==k for a,b in pairs) for k in range(1,7)}
    comp=[(a,b) for a,b in pairs if distance(d[a],d[b])==6]
    masked=[]
    for n in range(7):
        controls=[(m,mask) for m in d for mask in itertools.combinations(range(6),n)]
        unique=sum(sum(all(d[m][i]==s[i] for i in mask) for s in d.values())==1 for m,mask in controls)
        target=[mask for mask in itertools.combinations(range(6),n)]
        tu=sum(sum(all(x[i]==s[i] for i in mask) for s in d.values())==1 for mask in target)
        masked.append([n,unique,len(controls),tu,len(target)])
    return dict(modes=len(d),pairs=len(pairs),hamming=h,complements=len(comp),
                target_neighbors=[m for m,s in d.items() if distance(x,s)==1],
                target_complement=[m for m,s in d.items() if distance(x,s)==6],masked_unique=masked)

def build(root,out):
    p.build(root,out)
    src=out/'source'/'third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=replace_once(f.read_text(),'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'        pilotedge577(r,frames','        modesign581(r,frames,bu.start_sample,int(cfg.research_skip_start==bu.start_sample));\n        pilotedge577(r,frames')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),*map(str,sorted(src.glob('*.cpp'))),
        str(out/'source'/'paired.cpp'),'-o',str(out/'paired')],check=True)

def parse(l):
    z=list(map(float,l.split()[1:]));assert len(z)==24
    start,replay,j,native,same,prior,fit,ang,*arms=z
    out=[]
    for k in range(2):
        sign,tr,l,r,w0,w1,p0,p1=arms[8*k:8*k+8]
        passed=bool(same and prior and min(tr,l,r)>=b.FLOOR and min(w0,w1)<b.FLOOR)
        out.append(dict(sign=int(sign),qual=passed,phase15=bool(same and prior and min(tr,p0,p1)>=b.FLOOR),scores=[tr,l,r]))
    return dict(start=int(start),replay=int(replay),j=int(j),native=bool(native),same=bool(same),prior=bool(prior),arms=out)

def summarize(out,d):
    print(json.dumps(enumerate_modes(d)),flush=True)
    for path in sorted(out.glob('*.trace')):
        case=truth=None;selected=None;seen={}
        def finish():
            if case is None:return
            rows=[x for x in seen.values() if x['start']==selected]
            replay=max((x['replay'] for x in rows),default=0);rows=[x for x in rows if x['replay']==replay]
            by={x['j']:x for x in rows};assert len(by)==len(rows)
            arms=[]
            for arm in range(2):
                s={j:r['arms'][arm]['sign'] for j,r in by.items() if r['arms'][arm]['qual']}
                matches=[m for m,c in d.items() if all(c[j-9]==v for j,v in s.items())]
                arms.append(dict(s=s,compatible=matches,qual=len(s),wrong=sum(d['6400S'][j-9]!=v for j,v in s.items())))
            print(json.dumps(dict(tag=path.stem,case=case,truth=truth,selected=selected,replay=replay,arms=arms,rows=by)),flush=True)
        for l in path.read_text().splitlines():
            a=l.split()
            if not a:continue
            if a[0]=='CASE':finish();case=a[1:];truth=None;selected=None;seen={}
            elif a[0]=='TR560':truth=list(map(int,a[1:]))
            elif a[0]=='EX560':
                x=list(map(int,a[1:]))
                if selected is None and x[1]==0 and x[0]<truth[1]-480:selected=x[0]
            elif a[0]=='M581':
                x=parse(l);key=(x['start'],x['replay'],x['j'])
                if key in seen:assert seen[key]==x,(path,key)
                seen[key]=x
        finish()

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=('run','summarize','code'),required=True)
    a=a.parse_args();out=a.out.resolve();root=a.root.resolve();out.mkdir(parents=True,exist_ok=True)
    d=modes(root,out)
    if a.phase=='code':print(json.dumps(enumerate_modes(d)));return
    if a.phase=='summarize':summarize(out,d);return
    build(root,out)
    # Four fresh twin groups, distinct AWGN/Poor controls, short and long,
    # mixed/same-rate, modulated decoy and pure-noise tails.
    for i,(ch,fam,edge) in enumerate((('awgn','3200','quietblock'),('awgn','6400','boundary'),
        ('poor','decoy','boundary'),('poor','decoy','quietblock'))):
        if i==3:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        seed=5810001+i*100
        b.run(out,f'f-{ch}-{i}',seed,36,fam,ch,edge,seed,True,1)

if __name__=='__main__':main()
