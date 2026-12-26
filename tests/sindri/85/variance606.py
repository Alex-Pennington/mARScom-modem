#!/usr/bin/env python3
"""Controlled segment failure in the real Appendix C SecondPass::equalize routine.
Only a disposable copy is modified; no production receiver or packet acceptance test."""
import argparse
import hashlib
import subprocess
from pathlib import Path

def once(s, old, new):
    assert s.count(old)==1, old
    return s.replace(old,new)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    src=a.root.resolve()/'third_party/m110b-appc/src'
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    raw=(src/'appc_rx.cpp').read_bytes()
    print('RX_SHA256',hashlib.sha256(raw).hexdigest(),flush=True)
    s=raw.decode()
    s=once(s,'  std::vector<FrameRec> frames;\n\n private:',r'''  std::vector<FrameRec> frames;
  unsigned fault606 = 0, actual606 = 0;
  bool fix606 = false;
  FrameRec run606(double nv, bool multi, unsigned mask, bool fix) {
    fault606=mask; fix606=fix; actual606=0;
    FrameRec f; f.k0=400; f.pk=656; f.sigma2=0.2;
    for(int s=0;s<kDataLen;++s) {
      cd y(.4+.03*std::sin(s*.17),.2+.03*std::cos(s*.29));
      f.y.push_back(y); f.dec.push_back(decide(rate,y,-1));
    }
    frames.push_back(f);
    Cir c; c.ok=true; c.nvar=nv; c.kc=352; c.g.assign(kNg,cd(0));
    c.g[kG]=1;
    if(multi) c.g[kG+4]=cd(.35,.15);
    est.push_back(c); c.kc=700; est.push_back(c);
    equalize(0);
    return frames[0];
  }
 private:''')
    s=once(s,'      if (!dz.ok) continue;',r'''      if (dz.ok && (fault606 & (1u << (s0 / kSegLen)))) dz.ok=false;
      if (!dz.ok) {
        actual606 |= (1u << (s0 / kSegLen));
        if (fix606) s2sum += std::min(kDataLen, s0+kSegLen)-s0;
        continue;
      }''')
    s+=r'''
#include <cassert>
#include <numeric>
#include <iomanip>
#include <iostream>
int main() {
  using namespace appc;
  unsigned n=0, flips=0, reverse=0, zero=0; double err=0;
  for(bool multi:{false,true}) for(double nv:{.02,.3,1.0}) {
    std::vector<cf> r(2048);
    for(size_t j=0;j<r.size();++j)
      r[j]=cf(.7*std::sin(.19*j+.3*multi),.4*std::cos(.31*j+.23*multi));
    for(unsigned mask:{0u,1u,8u,128u,0x81u,0x55u,0xffu}) {
      SecondPass x(r,Mode{Rate::R6400,Intlv::S},64,0,false,false);
      SecondPass y(r,Mode{Rate::R6400,Intlv::S},64,0,false,false);
      FrameRec a=x.run606(nv,multi,mask,false), b=y.run606(nv,multi,mask,true);
      assert(x.actual606==mask && y.actual606==mask);
      assert(a.y==b.y && a.dec==b.dec && a.s2==b.s2 && a.s2.size()==256);
      for(size_t i=0;i<a.s2.size();++i) {
        assert(std::isfinite(a.s2[i]) && std::isfinite(a.y[i].real()) && std::isfinite(a.y[i].imag()));
        if(mask & (1u << (i/32))) {
          cd original(.4+.03*std::sin(i*.17),.2+.03*std::cos(i*.29));
          assert(a.s2[i]==1.f && a.y[i]==original && a.dec[i]==decide(Rate::R6400,original,-1));
        }
      }
      double effective=std::accumulate(a.s2.begin(),a.s2.end(),0.)/256;
      unsigned count=0;
      for(unsigned i=0;i<8;++i) count+=(mask>>i)&1u;
      double delta=count/8.;
      err=std::max(err,std::abs(effective-b.sigma2));
      assert(std::abs(effective-a.sigma2-delta)<1e-6);
      assert(std::abs(effective-b.sigma2)<1e-6);
      assert(std::abs(b.sigma2-a.sigma2-delta)<1e-12);
      assert(a.lost==(a.sigma2>.5) && b.lost==(b.sigma2>.5));
      if(mask==0){assert(a.sigma2==b.sigma2 && a.lost==b.lost);++zero;}
      ++n; flips+=(!a.lost && b.lost); reverse+=(a.lost && !b.lost);
      std::cout<<std::setprecision(9)<<"ROW "<<multi<<' '<<nv<<' '<<mask<<' '<<a.sigma2<<' '<<effective<<' '<<b.sigma2<<' '<<a.lost<<' '<<b.lost<<'\n';
    }
  }
  assert(n==42 && zero==6 && reverse==0);
  std::cout<<"PASS "<<n<<" nofault "<<zero<<" false_not_lost "<<flips<<" reverse "<<reverse<<" max_float_rounding "<<err<<'\n';
}
'''
    unit=out/'unit606.cpp'
    unit.write_text(s)
    cmd=['g++','-std=c++17','-O2','-pthread','-I'+str(src),str(unit),
         *map(str,sorted(f for f in src.glob('*.cpp') if f.name!='appc_rx.cpp')),'-o',str(out/'unit606')]
    subprocess.run(cmd,check=True)
    subprocess.run([str(out/'unit606')],check=True)
if __name__=='__main__':
    main()
