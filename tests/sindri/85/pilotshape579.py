"""579: local 13-tap mini-probe shape, disjoint held edges, no RX change.
Current target training only; same timing and observations for scalar/ridge.
Relative sign still depends on earlier independent fixed-sign evidence.
No mixed raw admission, no A/B or truth in fitting; diagnostics only.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import pilotedge577 as p
import physical560 as b
from eom555 import replace_once

CPP=r'''
struct Shape579 {
  bool support=false; double st=-100,rt=-100;
  double s0=-100,s1=-100,r0=-100,r1=-100;
  double f0=-100,f1=-100,phase0=-100,phase1=-100;
  double move=0,sym=0;
};
Shape579 shape579(const std::vector<cf>& r,const FrameRec& prev,
                  const std::vector<cd>& k) {
  Shape579 z;
  auto q=test577(r,prev,k);auto old=fit561(r,prev);
  if(!q.support||old.g.size()!=13||k.size()!=31)return z;
  long pk=prev.pk+kFrameLen;int base=q.base;
  // q's timing search train [23,37] +/-4. Extended training
  // [18,42] +/-4 remains disjoint from held [6,9],[51,54] +/-4.
  // Both scalar and ridge fitted on the same selected 25 target samples.
  cd xy(0);double xx=0;
  for(int n=18;n<=42;++n) {
    cd x=sample577(n,k,old.g),y(r[size_t(2*pk+base+n)]);
    xy+=std::conj(x)*y;xx+=std::norm(x);
  }
  if(xx<=0)return z;
  auto anchor=old.g;for(auto& x:anchor)x*=xy/xx;
  // Ridge towards scalar-adapted previous shape, fixed lambda=0.1 times
  // mean training Gram diagonal, no held fit or alternative choice.
  auto solve=[&](const std::vector<cd>& known,const std::vector<cd>& a,
                 std::vector<cd>& g)->bool {
    std::vector<cd> H(169,cd(0)),v(13,cd(0));double tr=0;
    for(int n=18;n<=42;++n) {
      cd y(r[size_t(2*pk+base+n)]);
      std::vector<cd> row(13,cd(0));
      for(int i=0;i<13;++i) {
        int t=n-(i-6);
        if(!(t%2)&&t>=0&&t/2<int(known.size()))row[i]=known[size_t(t/2)];
      }
      for(int i=0;i<13;++i) {
        v[i]+=std::conj(row[i])*y;tr+=std::norm(row[i]);
        for(int j=0;j<13;++j)H[13*i+j]+=std::conj(row[i])*row[j];
      }
    }
    double lambda=.1*tr/13.;
    if(lambda<=0)return false;
    for(int i=0;i<13;++i){H[13*i+i]+=lambda;v[i]+=lambda*a[i];}
    if(!solve_hpd(H,v,13))return false;
    g=v;return true;
  };
  std::vector<cd> g,negative=k,minus=anchor,gminus;
  for(auto& v:negative)v=-v;
  for(auto& v:minus)v=-v;
  if(!solve(k,anchor,g)||!solve(negative,minus,gminus))return z;
  z.support=true;double n0=0,n1=0;
  for(int i=0;i<13;++i){
    n0+=std::norm(anchor[i]);n1+=std::norm(g[i]-anchor[i]);
    z.sym=std::max(z.sym,std::abs(g[i]+gminus[i]));
  }
  z.move=std::sqrt(n1/std::max(n0,1e-30));
  const cd one(1),phase=std::polar(1.,15.*std::acos(-1.)/180.);
  z.st=fixed577(r,pk,base,k,anchor,18,42,one);
  z.rt=fixed577(r,pk,base,k,g,18,42,one);
  z.s0=fixed577(r,pk,base,k,anchor,6,9,one);
  z.s1=fixed577(r,pk,base,k,anchor,51,54,one);
  z.r0=fixed577(r,pk,base,k,g,6,9,one);
  z.r1=fixed577(r,pk,base,k,g,51,54,one);
  // Keep fixed earlier phase/sign separate; current LS cannot validate sign.
  z.f0=fixed577(r,pk,base,k,old.g,6,9,one);
  z.f1=fixed577(r,pk,base,k,old.g,51,54,one);
  z.phase0=fixed577(r,pk,base,k,g,6,9,phase);
  z.phase1=fixed577(r,pk,base,k,g,51,54,phase);
  return z;
}
void pilotshape579(const std::vector<cf>& r,const std::vector<FrameRec>& f,
                 const Mode& m,long start,int replay) {
  for(size_t j=8;j<18&&j<=f.size();++j) {
    auto q=test577(r,f[j-1],probe_seq(probe_sign(m,int(j+1))));
    auto h=test577(r,f[j-2],probe_seq(probe_sign(m,int(j))));
    auto t=shape579(r,f[j-1],probe_seq(probe_sign(m,int(j+1))));
    long pk=f[j-1].pk+kFrameLen,k0=pk-kDataLen;
    bool geom=q.support&&2*k0+q.base>=0&&2*(k0+255)+q.base<long(r.size());
    bool same=j<f.size()&&f[j].pk==pk&&f[j].k0==k0&&!f[j].slipped&&std::abs(f[j].pbase-q.base)<=4;
    bool hist=h.support&&std::min({h.priorfit,h.train,h.fixed0,h.fixed1,h.adapt0,h.adapt1})>=.4;
    std::fprintf(stderr,"Q579 %ld %d %zu %d %d %d %d %d %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g %.12g\n",
      start,replay,j+1,int(j<f.size()),int(geom),int(same),int(hist),int(t.support),
      q.priorfit,t.st,t.rt,t.s0,t.s1,t.r0,t.r1,t.f0,t.f1,t.phase0,t.phase1,t.move,t.sym);
  }
}
'''

def build(root,out):
    p.build(root,out)
    src=out/'source'/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp';s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'        pilotedge577(r,frames', '        pilotshape579(r,frames,m,bu.start_sample,int(cfg.research_skip_start==bu.start_sample));\n        pilotedge577(r,frames')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source'/'paired.cpp'),'-o',str(out/'paired')],check=True)

def parse(line):
    a=list(map(float,line.split()[1:]));assert len(a)==21,len(a)
    start,replay,frame,native,geom,same,hist,support,prior,st,rt,s0,s1,r0,r1,f0,f1,p0,p1,move,sym=a
    scalar=bool(support and min(prior,st,s0,s1)>=b.FLOOR)
    ridge=bool(support and min(prior,rt,r0,r1)>=b.FLOOR)
    signed=bool(hist and min(f0,f1)>=b.FLOOR)
    base=bool(geom and same and signed)
    return dict(start=int(start),replay=int(replay),frame=int(frame),native=bool(native),
        geom=bool(geom),same=bool(same),signed=signed,scalar=scalar,ridge=ridge,
        qualified_scalar=bool(base and scalar),qualified_ridge=bool(base and ridge),
        phase15=bool(base and support and min(prior,rt,p0,p1)>=b.FLOOR),
        scores=[st,rt,s0,s1,r0,r1,f0,f1,p0,p1],move=move,sym=sym)

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=truth=None;selected=None;seen={}
        def finish():
            if case is None:return
            v=[x for x in seen.values() if x['start']==selected]
            replay=max((x['replay'] for x in v),default=0)
            v=[x for x in v if x['replay']==replay]
            by={x['frame']:x for x in v};assert len(by)==len(v)
            print(json.dumps(dict(tag=path.stem,case=case,truth=truth,
                        selected=selected,replay=replay,rows=by)),flush=True)
        for line in path.read_text().splitlines():
            tok=line.split()
            if not tok:continue
            if tok[0]=='CASE':
                finish();case=tok[1:];truth=None;selected=None;seen={}
            elif tok[0]=='TR560':truth=list(map(int,tok[1:]))
            elif tok[0]=='EX560':
                x=list(map(int,tok[1:]))
                if selected is None and x[1]==0 and x[0]<truth[1]-480:selected=x[0]
            elif tok[0]=='Q579':
                x=parse(line);k=(x['start'],x['replay'],x['frame'])
                if k in seen:assert seen[k]==x,(path,k)
                seen[k]=x
        finish()

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=('run','summarize'),required=True)
    a=a.parse_args();out=a.out.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists():out.mkdir(parents=True);build(a.root.resolve(),out)
    os.environ.pop('SINDRI_NULL_NEXT',None)
    # The one B-only residual now examined with a different local shape fit.
    tag,s,t,edge,twin=b.RESIDUALS[5]
    b.run(out,'r-'+tag,s,36,'3200','poor',edge,t,twin,2)
    # Disjoint new twins, same control types as 577, no threshold tuning.
    for i,ch in enumerate(('awgn','poor')):
        for j,(family,edge) in enumerate((('3200','quietblock'),('6400','boundary'),
                                            ('decoy','boundary'),('decoy','quietblock'))):
            if j==3:os.environ['SINDRI_NULL_NEXT']='1'
            else:os.environ.pop('SINDRI_NULL_NEXT',None)
            seed=5790001+1000*i+100*j
            b.run(out,f'f-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)

if __name__=='__main__':main()
