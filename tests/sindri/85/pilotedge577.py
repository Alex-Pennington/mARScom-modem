"""577: held known-only mini-probe edge/identity diagnostic, no RX change.
Select timing and scalar on middle samples only, preserve exact raw guard.
Previous pilot fit, current known expected sign only; no A/B or TX truth.
Probe sign is conditional on the native mode and previous phase reference.
Do not infer adjacent mixed data/probe model or deliver any word.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess

import physical560 as b
import pilot561 as p
from eom555 import replace_once

CPP = r'''
// 577: independent held mini-probe ends, not mixed data/probe observations.
// Time index is T/2 relative to the expected probe center grid. [6,54]
// has no unknown symbol contribution under the 13-tap operator.
struct Test577 {
  bool support=false; int base=0; double priorfit=0,train=0;
  double fixed0=-100,fixed1=-100,adapt0=-100,adapt1=-100;
  double sign0=-100,sign1=-100,phase0=-100,phase1=-100;
  double fixedSign0=-100,fixedSign1=-100,angle=0;
};
cd sample577(int n,const std::vector<cd>& known,const std::vector<cd>& g) {
  cd y(0);
  for(int i=0;i<13;++i) {
    int t=n-(i-6);
    if(t%2 || t<0 || t/2>=int(known.size()))continue;
    y+=g[i]*known[size_t(t/2)];
  }
  return y;
}
double fixed577(const std::vector<cf>& r,long k,int base,
                const std::vector<cd>& known,const std::vector<cd>& g,
                int lo,int hi,cd a) {
  double en=0,se=0;
  for(int n=lo;n<=hi;++n) {
    long ix=2*k+base+n;
    if(ix<0||ix>=long(r.size()))return -100;
    cd y(r[size_t(ix)]),pred=a*sample577(n,known,g);
    en+=std::norm(y);se+=std::norm(y-pred);
  }
  return en>0 && std::isfinite(se)?std::max(-100.,1-se/en):-100.;
}
Test577 test577(const std::vector<cf>& r,const FrameRec& prev,
                const std::vector<cd>& target) {
  Test577 q;
  if(prev.probe.size()!=31||target.size()!=31)return q;
  // Earlier-only channel; use the same bounded full earlier fit as 561.
  auto old=fit561(r,prev);q.priorfit=old.fit;
  if(old.g.size()!=13)return q;
  const long k=prev.pk+kFrameLen;
  // Freeze all nine candidates' training support before any held score.
  // Train 23..37, range +/-4, held 6..13 and 47..54 on selected grid:
  // even across timing candidates the raw train/held windows do not overlap.
  if(2*k+old.base-4+6<0||2*k+old.base+4+54>=long(r.size()))return q;
  q.support=true;cd a(0);double best=-1;
  for(int d=-4;d<=4;++d) {
    cd xy(0);double xx=0,yy=0;
    for(int n=23;n<=37;++n) {
      cd pred=sample577(n,target,old.g),y(r[size_t(2*k+old.base+d+n)]);
      xy+=std::conj(pred)*y;xx+=std::norm(pred);yy+=std::norm(y);
    }
    if(xx<=0||yy<=0)continue;
    double score=std::norm(xy)/(xx*yy);
    if(score>best){best=score;q.train=score;q.base=old.base+d;a=xy/xx;}
  }
  if(best<0){q.support=false;return q;}
  const cd phase=std::polar(1.,15.*std::acos(-1.)/180.);
  q.angle=std::arg(a);
  q.fixed0=fixed577(r,k,q.base,target,old.g,6,13,cd(1));
  q.fixed1=fixed577(r,k,q.base,target,old.g,47,54,cd(1));
  q.adapt0=fixed577(r,k,q.base,target,old.g,6,13,a);
  q.adapt1=fixed577(r,k,q.base,target,old.g,47,54,a);
  q.sign0=fixed577(r,k,q.base,target,old.g,6,13,-a);
  q.sign1=fixed577(r,k,q.base,target,old.g,47,54,-a);
  q.phase0=fixed577(r,k,q.base,target,old.g,6,13,a*phase);
  q.phase1=fixed577(r,k,q.base,target,old.g,47,54,a*phase);
  q.fixedSign0=fixed577(r,k,q.base,target,old.g,6,13,cd(-1));
  q.fixedSign1=fixed577(r,k,q.base,target,old.g,47,54,cd(-1));
  return q;
}
void pilotedge577(const std::vector<cf>& r,const std::vector<FrameRec>& f,
                 const Mode& m,long start,int replay) {
  // F9..18 inclusive: mode signs (F9..14) and last probe of B2.
  // One next predicted probe when the native frame is absent. No invented
  // previous frames, no cross-lock search, no support outside actual r.
  for(size_t j=8;j<18&&j<=f.size();++j) {
    if(j<2)continue;
    const auto expected=probe_seq(probe_sign(m,int(j+1)));
    auto hist=test577(r,f[j-2],probe_seq(probe_sign(m,int(j))));
    auto t=test577(r,f[j-1],expected);
    const long pk=f[j-1].pk+kFrameLen;
    const long k0=pk-kDataLen;
    bool geom=2*k0+t.base>=0&&2*(k0+255)+t.base<long(r.size());
    const bool native=j<f.size();
    const bool same=native&&f[j].pk==pk&&f[j].k0==k0&&!f[j].slipped;
    // Native metadata compare AFTER test. Never used to fit current target.
    long grid=native?f[j].pk-pk:9999;
    int db=native?f[j].pbase-t.base:9999;
    int lost=native?int(f[j].lost):-1;
    std::fprintf(stderr,"Q577 %ld %d %zu %zu %d %d %ld %d %d %d %d %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n",
      start,replay,j+1,f.size(),int(native),int(same),grid,db,lost,int(geom),int(hist.support),int(t.support),
      hist.priorfit,hist.train,hist.fixed0,hist.fixed1,hist.adapt0,hist.adapt1,
      t.priorfit,t.train,t.fixed0,t.fixed1,t.adapt0,t.adapt1,t.sign0,t.sign1,
      t.phase0,t.phase1,t.fixedSign0,t.fixedSign1,t.angle);
  }
}
'''

def build(root,out):
    p.build(root,out)
    src=out/'source'/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp';s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    # The existing diagnostic block is inside the RX before A/B selection.
    s=replace_once(s,'        for(size_t b=1;b<=2;++b) {\n          physical560',
      '        pilotedge577(r,frames,m,bu.start_sample,int(cfg.research_skip_start==bu.start_sample));\n        for(size_t b=1;b<=2;++b) {\n          physical560')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source'/'paired.cpp'),'-o',str(out/'paired')],check=True)

def parse(line):
    z=list(map(float,line.split()[1:]));assert len(z)==31,len(z)
    start,replay,frame,n,native,same,grid,db,lost,geom,hs,ts,*a=z
    hp,ht,hf0,hf1,ha0,ha1,pr,tr,f0,f1,a0,a1,s0,s1,p0,p1,fs0,fs1,angle=a
    # Reuse frozen .4 from 560. All gates defined before fresh results.
    hist=bool(hs and min(hp,ht,hf0,hf1,ha0,ha1)>=b.FLOOR)
    adapted=bool(ts and min(pr,tr,a0,a1)>=b.FLOOR)
    signed=bool(hist and adapted and min(f0,f1)>=b.FLOOR)
    # Mismatch arms change ONLY held predictions, never timing/training.
    wrong_sign=bool(hist and ts and min(pr,tr,fs0,fs1,s0,s1)>=b.FLOOR)
    phase15=bool(hist and ts and min(pr,tr,f0,f1,p0,p1)>=b.FLOOR)
    # Native metadata is not evidence of correct identity; used as an
    # additional geometric qualification only in this offline diagnostic.
    return dict(start=int(start),replay=int(replay),frame=int(frame),frames=int(n),
       native=bool(native),same=bool(same),grid=int(grid),base_delta=int(db),lost=int(lost),
       raw=bool(geom and ts),history=hist,adapted=adapted,signed=signed,wrong_sign=wrong_sign,
       phase15=phase15,qualified=bool(signed and geom and same and abs(db)<=4),
       prior=pr,train=tr,fixed=[f0,f1],adapt=[a0,a1],phase=[p0,p1],sign=[s0,s1],angle=angle)

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=truth=None;selected=None;seen={}
        def finish():
            if case is None:return
            v=[x for x in seen.values() if x['start']==selected]
            # Same-start replay if present always, independent of TX truth.
            replay=max((x['replay'] for x in v),default=0)
            v=[x for x in v if x['replay']==replay]
            by={x['frame']:x for x in v}
            assert len(by)==len(v)
            # Both first hypothetical B2 pilot and final pilot retained.
            print(json.dumps(dict(tag=path.stem,case=case,truth=truth,
               selected=selected,replay=replay,rows=by)),flush=True)
        for line in path.read_text().splitlines():
            a=line.split()
            if not a:continue
            if a[0]=='CASE':
                finish();case=a[1:];truth=None;selected=None;seen={}
            elif a[0]=='TR560':truth=list(map(int,a[1:]))
            elif a[0]=='EX560':
                x=list(map(int,a[1:]))
                if selected is None and x[1]==0 and x[0]<truth[1]-480:selected=x[0]
            elif a[0]=='Q577':
                x=parse(line)
                k=(x['start'],x['replay'],x['frame'])
                if k in seen:assert seen[k]==x,(path,k)
                seen[k]=x
        finish()

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a.add_argument('--phase',choices=('residual','fresh','summarize'),required=True)
    a=a.parse_args();out=a.out.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists():out.mkdir(parents=True);build(a.root.resolve(),out)
    os.environ.pop('SINDRI_NULL_NEXT',None)
    if a.phase=='residual':
        # Latest B-only residual and separately withheld short-suffix residual
        for tag,s,t,edge,twin in (b.RESIDUALS[2],b.RESIDUALS[5]):
            b.run(out,'r-'+tag,s,36,'3200','poor',edge,t,twin,2)
    else:
        # 8 disjoint synthetic short/long paired messages, including missing
        # continuation, mode-mixed and same-rate joins, decoy and noise.
        for i,ch in enumerate(('awgn','poor')):
            for j,(family,edge) in enumerate((('3200','quietblock'),('6400','boundary'),
                                               ('decoy','boundary'),('decoy','quietblock'))):
                if j==3:os.environ['SINDRI_NULL_NEXT']='1'
                else:os.environ.pop('SINDRI_NULL_NEXT',None)
                seed=5770001+1000*i+100*j
                b.run(out,f'f-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)

if __name__=='__main__':main()
