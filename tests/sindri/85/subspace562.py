"""Bounded two-history pilot-subspace forecast, following 561.

Freeze common support, two-scalar ridge, conditioning and held sample floor
before testing. No decision or delivery change. Fit only first-half pilot
samples; last-half is held. Re-evaluate prior calibration before forecast.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import pilot561 as prev
import physical560 as base
from eom555 import replace_once

CPP=r'''
// 562: two prior shapes on a common absolute sample grid. Common lag only;
// no held sample is used for selecting lag, shape or coefficients.
struct Split562 { double train=0,held=-100,condition=0; int lag=0,count=0; };
cd at562(const Shape561& s,const std::vector<cd>& known,long pk,long n,int lag) {
  cd v(0);
  for(int i=0;i<int(s.g.size());++i) {
    const long t=n-s.base-lag-(i-6);
    if(t&1)continue;
    const long j=t/2-pk;
    if(j>=0&&j<long(known.size()))v+=s.g[i]*known[size_t(j)];
  }
  return v;
}
Split562 split562(const std::vector<cf>& r,long pk,const std::vector<cd>& known,
                  const Shape561& a,const Shape561& b) {
  if(known.size()!=31||a.g.size()!=13||b.g.size()!=13||
     std::abs(a.base-b.base)>4)return {};
  const std::vector<cd> first(known.begin(),known.begin()+13);
  const std::vector<cd> last(known.end()-13,known.end());
  Split562 best; cd ca(0),cb(0);
  for(int d=-4;d<=4;++d) {
    long lo=2*pk+std::max(a.base,b.base)+d+6;
    long hi=2*(pk+12)+std::min(a.base,b.base)+d-6;
    if(lo<0||hi>=long(r.size())||hi-lo+1<9)continue;
    double aa=0,bb=0,yy=0; cd ab(0),ay(0),by(0);
    for(long n=lo;n<=hi;++n) {
      cd x=at562(a,first,pk,n,d),z=at562(b,first,pk,n,d),y(r[size_t(n)]);
      aa+=std::norm(x);bb+=std::norm(z);yy+=std::norm(y);
      ab+=std::conj(x)*z;ay+=std::conj(x)*y;by+=std::conj(z)*y;
    }
    if(aa<=0||bb<=0||yy<=0)continue;
    double sa=std::sqrt(aa),sb=std::sqrt(bb);
    cd rho=ab/(sa*sb);double delta=1-std::norm(rho);
    if(delta<.01)continue; // refuse nearly collinear shapes; squared coherence < .99
    // Normalize each column. Fixed 2% ridge on both scalars.
    constexpr double diag=1.02; const double det=diag*diag-std::norm(rho);
    const cd y1=ay/sa,y2=by/sb;
    cd c1=(diag*y1-rho*y2)/(det*sa),c2=(diag*y2-std::conj(rho)*y1)/(det*sb);
    double err=0;
    for(long n=lo;n<=hi;++n)
      err+=std::norm(cd(r[size_t(n)])-c1*at562(a,first,pk,n,d)-c2*at562(b,first,pk,n,d));
    double train=1-err/yy;
    if(std::isfinite(train)&&train>best.train) {
      best.train=train;best.condition=delta;best.lag=d;best.count=int(hi-lo+1);ca=c1;cb=c2;
    }
  }
  if(!best.count)return best;
  const long kk=pk+18;
  long lo=2*kk+std::max(a.base,b.base)+best.lag+6;
  long hi=2*(kk+12)+std::min(a.base,b.base)+best.lag-6;
  if(lo<0||hi>=long(r.size())||hi-lo+1!=best.count)return best;
  double yy=0,err=0;
  for(long n=lo;n<=hi;++n) {
    cd y(r[size_t(n)]);yy+=std::norm(y);
    err+=std::norm(y-ca*at562(a,last,kk,n,best.lag)-cb*at562(b,last,kk,n,best.lag));
  }
  if(yy>0&&std::isfinite(err))best.held=std::max(-100.,1-err/yy);
  return best;
}
void subspace562(const std::vector<cf>& r,const std::vector<FrameRec>& frames,
                 const Mode& m,size_t block,int fpb) {
  const size_t nf=block*size_t(fpb);
  if(nf<3||nf>frames.size()||nf+3>=size_t(kFramesPerSuper))return;
  const auto&a=frames[nf-3];const auto&b=frames[nf-2];const auto&c=frames[nf-1];
  if(a.probe.size()!=31||b.probe.size()!=31||c.probe.size()!=31)return;
  auto ga=fit561(r,a),gb=fit561(r,b),gc=fit561(r,c);
  auto ck=split562(r,c.pk,c.probe,ga,gb);
  std::fprintf(stderr,"PS562 %zu %.8g",block,gc.fit);
  auto print=[](const Split562& q) { std::fprintf(stderr," %.8g %.8g %.8g %d %d",q.train,q.held,q.condition,q.lag,q.count); };
  print(ck);
  for(size_t j=0;j<3;++j) {
    long pk=c.pk+31+long(j)*kFrameLen+kDataLen;
    print(split562(r,pk,probe_seq(probe_sign(m,int(nf+j+1))),gb,gc));
  }
  std::fprintf(stderr,"\n");
}
'''

def patch(root,out):
    work=out/'source';src=work/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp';s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'          pilot561(r,frames,m,b,fpb);','          pilot561(r,frames,m,b,fpb);\n          subspace562(r,frames,m,b,fpb);')
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(work/'paired.cpp'),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

def classify(ln,phy):
    a=list(map(float,ln.split()[1:]));assert len(a)==22,len(a)
    block,fit,*z=a
    groups=[z[i:i+5] for i in range(0,20,5)]
    floor=base.FLOOR
    def good(q):return q[0]>=floor and q[1]>=floor and q[4]>=9
    hist=fit>=floor and good(groups[0])
    support=sum(map(good,groups[1:]))
    c=hist and support>=2
    sync=phy['sync_offset'] is not None and min(phy['sync'])>=floor
    outcome='continue' if c and not sync else 'sync' if sync and not c else 'conflict' if c else 'unknown'
    return dict(block=int(block),fit=fit,groups=groups,history_pass=hist,support=support,decision=outcome)

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=truth=ex=phy=p561=None;start=None;seen={}
        for ln in path.read_text().splitlines():
            tok=ln.split()
            if not tok:continue
            if tok[0]=='CASE':case=tok[1:];truth=ex=phy=p561=None;start=None;seen={}
            elif tok[0]=='TR560':truth=list(map(int,tok[1:]))
            elif tok[0]=='EX560':
                ex=list(map(int,tok[1:]));phy=p561=None
                if start is None and ex[1]==0 and ex[0]<truth[1]-480:start=ex[0]
            elif tok[0]=='PH560':phy=base.classify(ln)
            elif tok[0]=='PI561':p561=prev.classify(ln,phy)
            elif tok[0]=='PS562':
                if ex[0]!=start or start is None:continue
                p=classify(ln,phy);assert p['block']==phy['block']==p561['block']
                key=(ex[0],ex[1],p['block'])
                if key in seen:
                    assert seen[key]==p
                    continue
                seen[key]=p
                print(json.dumps({'tag':path.stem,'case':case,'truth':truth,'extent':ex,
                                  'p560':phy,'p561':p561,'p562':p}),flush=True)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=['residual','fresh','summarize'],required=True)
    a=a.parse_args();out=a.out.resolve();root=a.root.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists():out.mkdir(parents=True);prev.build(root,out);patch(root,out)
    os.environ.pop('SINDRI_NULL_NEXT',None)
    if a.phase=='residual':
        # Only 561's unresolved prior residual and the fresh held-out miss.
        base.run(out,'5571201',5571201,36,'3200','poor','quietblock',5571201,True,2)
        base.run(out,'5611201',5611201,36,'3200','poor','boundary',5611201,True,1)
    else:
        # Disjoint fresh 12 twins, on the same known prefix. No tune after results.
        for i,ch in enumerate(('awgn','poor')):
            for j,(family,edge) in enumerate((('3200','quietblock'),('6400','boundary'),('decoy','quietblock'))):
                seed=5620001+1000*i+100*j
                if j==2:os.environ['SINDRI_NULL_NEXT']='1'
                else:os.environ.pop('SINDRI_NULL_NEXT',None)
                base.run(out,f'fresh-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)
if __name__=='__main__':main()
