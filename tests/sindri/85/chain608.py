#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Actual SecondPass append/finish, linear then cubic interpolation, on deterministic
synthetic matched-filter samples and legal-symbol FrameRec inputs. Read-only diagnostics."""
import argparse,hashlib,subprocess
from pathlib import Path
from reach608 import once

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();src=a.root.resolve()/'third_party/m110b-appc/src';out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    raw=(src/'appc_rx.cpp').read_bytes();print('RX_SHA256',hashlib.sha256(raw).hexdigest(),flush=True)
    s=raw.decode()
    s=once(s,'bool solve_hpd(std::vector<cd>& A, std::vector<cd>& b, int n) {',r'''
struct TraceChain608 {long est=0, design=0, fail=0, bad=0, priors=0,
  fallbacks=0, skip=0, exclude_lost=0, eq=0;double min_pivot=1e100;};
static TraceChain608 tc608;
static bool t608=false;
bool solve_hpd(std::vector<cd>& A, std::vector<cd>& b, int n) {
  if(t608) { if(n==kNg)++tc608.est;else if(n==kNf)++tc608.design; }
''')
    s=once(s,'    if (!(d > 1e-12)) return false;',r'''    if(t608) {
      if(std::isfinite(d))tc608.min_pivot=std::min(tc608.min_pivot,d);else ++tc608.bad;
      if(!(d>1e-12)) ++tc608.fail;
    }
    if (!(d > 1e-12)) return false;''')
    s=once(s,'      if (!fr.lost) known.push_back({fr.k0, &fr.dec});',r'''      if(t608&&fr.lost)++tc608.exclude_lost;
      if (!fr.lost) known.push_back({fr.k0, &fr.dec});''')
    s=once(s,'    if (p < F && !frames[p].lost) known.push_back({frames[p].k0, &frames[p].dec});',r'''    if(t608&&p<F&&frames[p].lost)++tc608.exclude_lost;
    if (p < F && !frames[p].lost) known.push_back({frames[p].k0, &frames[p].dec});''')
    s=once(s,'    est[p] = estimate_cir(r, base, ka, syms, valid, prior, double(kc));',r'''    if(t608&&prior)++tc608.priors;
    est[p] = estimate_cir(r, base, ka, syms, valid, prior, double(kc));
    if(t608&&!est[p].ok&&prior)++tc608.fallbacks;''')
    s=once(s,'    if (!a.ok || !b.ok || fr.slipped) return;  // keep the first-pass output',r'''    if(t608&&(!a.ok||!b.ok||fr.slipped))++tc608.skip;
    if (!a.ok || !b.ok || fr.slipped) return;  // keep the first-pass output
    if(t608)++tc608.eq;''')
    s+=r'''
#include <cassert>
#include <random>
#include <iomanip>
#include <iostream>
#include <numeric>
int main(){
  using namespace appc;
  long group=0,frames=0,lost_in=0,lost_b=0,lost_c=0,hard_b=0,hard_c=0;
  double peak=0,variance_error=0;
  const Mode mode{Rate::R6400,Intlv::S};
  for(int shape=0;shape<3;++shape)for(double noise:{.005,.25})
    for(bool distressed:{false,true}){
    ++group;std::mt19937 rng(6080201+group);std::normal_distribution<double> gauss(0,1);
    long sync=64;std::vector<cd> sy(sync,cd(0)),truth;
    auto pre=psk_seq(std::vector<uint8_t>(kSyncSyms.begin(),kSyncSyms.end()));
    auto mb=psk_seq(mode_block(mode));pre.insert(pre.end(),mb.begin(),mb.end());
    sy.insert(sy.end(),pre.begin(),pre.end());
    std::vector<FrameRec> input;
    for(int j=0;j<5;++j){
      FrameRec f; f.k0=long(sy.size());f.pk=f.k0+kDataLen;
      // A controlled initial FrameRec: legal truth mapped plus known perturbation;
      // it is not a claim to have run the real first pass.
      f.lost=distressed&&(j==1||j==3);f.sigma2=f.lost?1.:.18;
      for(int k=0;k<kDataLen;++k){
        cd v=cd(map_symbol(Rate::R6400,rng()%16,0));assert(decide(mode.rate,v,-1)==v);sy.push_back(v);truth.push_back(v);
        double ni=gauss(rng),nr=gauss(rng),sigma=f.lost?.70:.06;
        cd y=v+sigma*cd(nr,ni);f.y.push_back(y);f.dec.push_back(decide(mode.rate,y,-1));
      }
      f.probe=probe_seq(j%2?-1:1);sy.insert(sy.end(),f.probe.begin(),f.probe.end());
      input.push_back(f);
    }
    sy.resize(sy.size()+64,cd(0));
    std::vector<cf> r(sy.size()*2);
    for(size_t i=0;i<r.size();++i){
      long j=long(i/2);double t=double(j-input[1].k0)/kDataLen;
      // Dynamic deep local fade, phase-changing separated echo, and near-cancel
      // close echo. Actual channel varies in matched-filter coordinates.
      double a=shape==0?1.:shape==1?(.0001+.9999*std::min(1.,std::abs(t))):.65;
      std::vector<cd> g(kNg);g[kG]=a;
      if(shape==1)g[kG+4]=std::polar(.8,.9*std::sin(.007*j));
      if(shape==2)g[kG+2]=std::polar(.6499,3.14159265+.5*std::sin(.002*j));
      cd z(0);for(int h=0;h<kNg;++h){
        long k=long(i)-(h-kG);if(!(k&1)&&k>=0&&k/2<long(sy.size()))z+=g[h]*sy[k/2];
      }
      double ni=gauss(rng),nr=gauss(rng);z+=noise*cd(nr,ni);r[i]=cf(z);
      peak=std::max(peak,double(std::abs(r[i])));
      assert(std::isfinite(peak)&&peak<12);
    }
    auto run=[&](bool trace){
      t608=trace;SecondPass b(r,mode,sync,0,false,false);
      for(const auto& f:input)b.append(f);b.finish();
      SecondPass c(r,mode,sync,0,false,true);
      for(const auto& f:b.frames)c.append(f);c.finish();
      return std::make_pair(b.frames,c.frames);
    };
    auto x=run(false),y=run(true);
    for(int j=0;j<5;++j){
      ++frames;lost_in+=input[j].lost;lost_b+=y.first[j].lost;lost_c+=y.second[j].lost;
      for(int pass=0;pass<2;++pass){
        const auto& f=pass?y.second[j]:y.first[j];const auto& q=pass?x.second[j]:x.first[j];
        assert(f.y==q.y&&f.dec==q.dec&&f.s2==q.s2&&f.lost==q.lost&&f.sigma2==q.sigma2);
        assert(f.k0==q.k0&&f.pk==q.pk&&f.probe==q.probe&&f.s2.size()==kDataLen);
        double m=std::accumulate(f.s2.begin(),f.s2.end(),0.)/kDataLen;
        variance_error=std::max(variance_error,std::abs(m-f.sigma2));
        for(int k=0;k<kDataLen;++k){
          assert(std::isfinite(f.s2[k])&&std::isfinite(f.y[k].real())&&std::isfinite(f.y[k].imag()));
          if(f.dec[k]!=truth[j*kDataLen+k]){if(pass)++hard_c;else ++hard_b;}
        }
      }
    }
  }
  std::cout<<std::setprecision(12)<<"GROUP "<<group<<" FRAMES "<<frames<<" PAIRS "<<2*frames
    <<" LOST_IN "<<lost_in<<" LOST_B "<<lost_b<<" LOST_C "<<lost_c<<" HARD_B "<<hard_b<<" HARD_C "<<hard_c
    <<" VARIANCE_ERROR "<<variance_error<<" peak "<<peak<<"\n"
    <<"HPD_EST "<<tc608.est<<" HPD_DFE "<<tc608.design<<" FAIL "<<tc608.fail<<" nonfinite "<<tc608.bad
    <<" priors "<<tc608.priors<<" fallback "<<tc608.fallbacks<<" lost_exclusions "<<tc608.exclude_lost
    <<" frames_equalized "<<tc608.eq<<" skipped "<<tc608.skip<<" min_pivot "<<tc608.min_pivot<<"\n";
  assert(group==12&&frames==60);
}
'''
    u=out/'chain608.cpp';u.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),str(u),
        *map(str,sorted(f for f in src.glob('*.cpp') if f.name!='appc_rx.cpp')),'-o',str(out/'chain608')],check=True)
    subprocess.run([str(out/'chain608')],check=True)
if __name__=='__main__':main()
