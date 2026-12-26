"""Test time-local phase/timing adaptation without training on scored symbols.

Follow-up to 560 (strict prior complex-gain forecast failed Poor). Search old
known-probe timing before the boundary, then fit one scalar and bounded lag
on the first 13 symbols of each held probe. Predict the last 13 without
refit; 5 middle symbols and FIR model guards separate the two observation
windows. This is physical evidence, not a payload or endpoint admission rule.
"""
import argparse
import json
from pathlib import Path
import os
import subprocess
import physical560 as base
from eom555 import replace_once

CPP=r'''
// 561: same 13-tap native physical operator, coordinate and scalar are
// selected solely on earlier known symbols. Do not use the held half.
struct Shape561 { std::vector<cd> g; int base=0; double fit=-1; };
Shape561 fit561(const std::vector<cf>& r,const FrameRec& fr) {
  Shape561 best;
  for(int d=-12;d<=12;++d) {
    std::vector<cd> g;
    const double f=probe_fit(r,fr.pk,fr.pbase+d,fr.probe,&g);
    if(!g.empty()&&f>best.fit)best={g,fr.pbase+d,f};
  }
  return best;
}
struct Split561 { double train=0, held=-100, coherence=0; int shape=-1,base=0; };
Split561 split561(const std::vector<cf>& r,long pk,const std::vector<cd>& known,
                  const std::vector<Shape561>& shapes) {
  if(known.size()!=31)return {};
  const std::vector<cd> first(known.begin(),known.begin()+13);
  const std::vector<cd> last(known.end()-13,known.end());
  Split561 best; cd gain(0);
  for(size_t j=0;j<shapes.size();++j) {
    const auto& shape=shapes[j];
    if(shape.g.empty())continue;
    for(int d=-4;d<=4;++d) {
      // template_fit only estimates scalar on first known symbols.
      cd a(0);
      double f=template_fit(r,pk,shape.base+d,first,shape.g,&a);
      if(f>best.train) {
        best.train=f;best.shape=int(j);best.base=shape.base+d;gain=a;
      }
    }
  }
  if(best.shape<0)return best;
  auto g=shapes[size_t(best.shape)].g;
  for(auto& v:g)v*=gain;
  // match560 requires >=26 samples for normal 31+ spans. Here each half
  // deliberately has only 13 samples after a 6 T/2 edge guard per side;
  // use the same direct inner product, exact support, without refit.
  const long kk=pk+18;
  cd dot(0);double xx=0,yy=0,err=0;size_t count=0;
  for(long n=2*kk+best.base+6;n<=2*(kk+long(last.size())-1)+best.base-6;++n) {
    if(n<0||n>=long(r.size()))return best;
    cd p(0);
    for(int i=0;i<int(g.size());++i) {
      long t=n-best.base-(i-6);
      if(t&1)continue;
      long j=t/2-kk;
      if(j>=0&&j<long(last.size()))p+=g[i]*last[size_t(j)];
    }
    cd y(r[size_t(n)]);
    dot+=std::conj(p)*y;xx+=std::norm(p);yy+=std::norm(y);err+=std::norm(y-p);++count;
  }
  if(count!=13||xx<=0||yy<=0||!std::isfinite(err))return best;
  best.held=std::max(-100.,1-err/yy);best.coherence=std::norm(dot)/(xx*yy);
  return best;
}
void pilot561(const std::vector<cf>& r,const std::vector<FrameRec>& frames,
              const Mode& m,size_t block,int fpb) {
  const size_t nf=block*size_t(fpb);
  if(nf<3||nf>frames.size()||nf+3>=size_t(kFramesPerSuper))return;
  const auto&a=frames[nf-3];const auto&b=frames[nf-2];const auto&c=frames[nf-1];
  if(a.probe.size()!=31||b.probe.size()!=31||c.probe.size()!=31)return;
  auto ga=fit561(r,a),gb=fit561(r,b),gc=fit561(r,c);
  // Predict last preceding known probe before using it for a later forecast.
  const auto check=split561(r,c.pk,c.probe,{ga,gb});
  long boundary=c.pk+31;
  std::fprintf(stderr,"PI561 %zu %.8g %.8g %.8g %d %d %d %.8g %.8g %.8g %d",
    block,ga.fit,gb.fit,gc.fit,ga.base-a.pbase,gb.base-b.pbase,gc.base-c.pbase,
    check.train,check.held,check.coherence,check.base-c.pbase);
  for(size_t j=0;j<3;++j) {
    long pk=boundary+long(j)*kFrameLen+kDataLen;
    auto q=split561(r,pk,probe_seq(probe_sign(m,int(nf+j+1))),{gb,gc});
    std::fprintf(stderr," %.8g %.8g %.8g %d",q.train,q.held,q.coherence,q.base-c.pbase);
  }
  std::fprintf(stderr,"\n");
}
'''

def build(root,out):
    base.build(root,out)
    work=out/'source';src=work/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp';s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'        for(size_t b=1;b<=2;++b)\n          physical560(r,frames,dets,m,start2,b,fpb);',
        '        for(size_t b=1;b<=2;++b) {\n          physical560(r,frames,dets,m,start2,b,fpb);\n          pilot561(r,frames,m,b,fpb);\n        }')
    f.write_text(s)
    f=work/'paired.cpp';s=f.read_text()
    s=replace_once(s,'const size_t signal_end = (kSyncLen + kModeBlockLen + kept_frames * kFrameLen) * 4 + 32;',
        'const size_t signal_end = std::getenv("SINDRI_NULL_NEXT") ? 0 : (kSyncLen + kModeBlockLen + kept_frames * kFrameLen) * 4 + 32;')
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

def classify(ln,phy):
    a=list(map(float,ln.split()[1:]));assert len(a)==23,len(a)
    block,af,bf,cf,ad,bd,cd,ct,ch,cc,cl,*q=a
    train=q[0::4];held=q[1::4];coh=q[2::4];lag=q[3::4]
    # Frozen .40 threshold as 560. Do not substitute coherence for the
    # held signed fixed-gain score if a split does not validate.
    floor=base.FLOOR
    passed=ct>=floor and ch>=floor and cf>=floor
    support=sum(t>=floor and h>=floor for t,h in zip(train,held))
    c=passed and support>=2
    sync=phy['sync_offset'] is not None and min(phy['sync'])>=floor
    outcome='continue' if c and not sync else 'sync' if sync and not c else 'conflict' if c else 'unknown'
    return {'block':int(block),'fit':[af,bf,cf],'fit_lags':[ad,bd,cd],
            'history':[ct,ch,cc,cl],'train':train,'held':held,'coherence':coh,'lag':lag,
            'history_pass':passed,'support':support,'decision':outcome}

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=truth=ex=phy=None;start=None;seen={}
        for ln in path.read_text().splitlines():
            tok=ln.split()
            if not tok:continue
            if tok[0]=='CASE':case=tok[1:];truth=ex=phy=None;start=None;seen={}
            elif tok[0]=='TR560':truth=list(map(int,tok[1:]))
            elif tok[0]=='EX560':
                ex=list(map(int,tok[1:]));phy=None
                if start is None and ex[1]==0 and ex[0]<truth[1]-480:start=ex[0]
            elif tok[0]=='PH560':phy=base.classify(ln)
            elif tok[0]=='PI561':
                if ex[0]!=start or start is None:continue
                p=classify(ln,phy);assert p['block']==phy['block']
                key=(ex[0],ex[1],p['block'])
                if key in seen:
                    assert seen[key]==p
                    continue
                seen[key]=p
                print(json.dumps({'tag':path.stem,'case':case,'truth':truth,'extent':ex,
                                  'p560':phy,'p561':p}),flush=True)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=['residual','fresh','summarize'],required=True)
    a=a.parse_args();out=a.out.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists():out.mkdir(parents=True);build(a.root.resolve(),out)
    os.environ.pop('SINDRI_NULL_NEXT',None)
    if a.phase=='residual':
        for tag,s,t,edge,twin in base.RESIDUALS:
            base.run(out,tag,s,36,'3200','poor',edge,t,twin,2)
    else:
        # Fresh 20 disjoint true-short/longer-codeword twins: same and mixed
        # joins, boundary, truncated modulated decoy, and pure noise tail.
        for i,ch in enumerate(('awgn','poor')):
            for j,(family,edge) in enumerate((('3200','quietblock'),('6400','quietblock'),
                                               ('3200','boundary'),('decoy','boundary'),
                                               ('decoy','quietblock'))):
                seed=5610001+1000*i+100*j
                if j==4:os.environ['SINDRI_NULL_NEXT']='1'
                else:os.environ.pop('SINDRI_NULL_NEXT',None)
                base.run(out,f'fresh-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)
if __name__=='__main__':main()
