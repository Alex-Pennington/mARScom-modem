#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Appendix C CIR/DFE HPD reachability under bounded finite synthetic samples.
No forced faults or production change. Trace pivots on/off and compare entire outputs."""
import argparse,hashlib,subprocess
from pathlib import Path

def once(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();src=a.root.resolve()/'third_party/m110b-appc/src'
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    raw=(src/'appc_rx.cpp').read_bytes()
    print('RX_SHA256',hashlib.sha256(raw).hexdigest(),flush=True)
    s=raw.decode()
    s=once(s,'bool solve_hpd(std::vector<cd>& A, std::vector<cd>& b, int n) {',r'''
// Observation only, no modified pivot/solve values.
struct Trace608 {
  long calls=0, failures=0, bad=0;
  double min_pivot=1e100, max_diag=0;
};
static Trace608 tr608[2];
static bool trace608=false;
bool solve_hpd(std::vector<cd>& A, std::vector<cd>& b, int n) {
  auto& tr=tr608[n==kNg?0:1];
  if(trace608) {
    ++tr.calls;
    for (int j=0;j<n;++j) tr.max_diag=std::max(tr.max_diag,std::abs(A[size_t(j)*n+j]));
  }
''')
    s=once(s,'    if (!(d > 1e-12)) return false;',r'''    if(trace608) {
      if(std::isfinite(d)) tr.min_pivot=std::min(tr.min_pivot,d);
      else ++tr.bad;
      if(!(d>1e-12)) ++tr.failures;
    }
    if (!(d > 1e-12)) return false;''')
    s+=r'''
#include <cassert>
#include <iomanip>
#include <iostream>
#include <random>
#include <limits>
static bool finite608(const appc::cd& v) {
  return std::isfinite(v.real())&&std::isfinite(v.imag());
}
int main() {
  using namespace appc;
  std::cout<<std::setprecision(12);
  long units=0,ests=0,est_reject=0,est_hpd=0,designs=0,dferej=0,
       sparse_reject=0,dfefinite=0,estfinite=0,na=0,pairs=0;
  double max_sample=0,min_nv=1e100,max_nv=0,max_g=0,min_beta=1.,max_beta=0;
  // Check PSD of actual noise covariance by ordinary Cholesky via native
  // solve, but don't count this mathematical verification in tested DFE calls.
  const auto& acf=mf_noise_acf();
  std::vector<cd> n(size_t(kNf)*kNf),v(kNf,cd(0));
  for(int i=0;i<kNf;++i)for(int j=0;j<kNf;++j)
    n[size_t(i)*kNf+j]=acf[std::abs(i-j)];
  bool acf_ok=solve_hpd(n,v,kNf);
  double acf_pivot=1e100;
  if(acf_ok)for(int j=0;j<kNf;++j)acf_pivot=std::min(acf_pivot,std::norm(n[size_t(j)*kNf+j]));
  std::cout<<"ACF "<<acf_ok<<" min_pivot "<<acf_pivot<<"\n";

  // 3 legal native constellations of symbol history (rank deficient fixed,
  // alternating, disjoint seed pseudo-random); 5 physical normalized tap
  // shapes: single, close cancellation, two delayed taps, long separated
  // echo, zero; 4 gains; 3 bounded complex Gaussian noise levels.
  // Use contiguous 112/40/12 valid-symbol windows (12 has too few equations),
  // then form estimates on distinct non-overlapping sample intervals.
  for(int hist=0;hist<3;++hist)for(int shape=0;shape<5;++shape)
    for(double gain:{1e-5,.02,.5,2.})for(double noise:{0.,1e-5,.20})
      for(int valid_n:{112,40,12}) {
    ++units;
    std::mt19937 rng(6080101+unsigned(units));
    std::normal_distribution<double> normal(0.,1.);
    std::vector<cd> sy(352);
    for(size_t k=0;k<sy.size();++k) {
      unsigned digit=hist==0?0:hist==1?(k%2?11:0):rng()%16;
      sy[k]=cd(map_symbol(Rate::R6400,digit,0));
      assert(finite608(sy[k])&&decide(Rate::R6400,sy[k],-1)==sy[k]);
    }
    std::vector<cd> g(kNg);
    if(shape!=4)g[kG]=gain;
    if(shape==1)g[kG+1]=-gain*.9999;
    if(shape==2)g[kG+4]=std::polar(gain*.99,.37);
    if(shape==3)g[kG+12]=std::polar(gain*.95,1.1);
    std::vector<cf> r(2*sy.size());
    for(size_t i=0;i<r.size();++i){
      cd z(0.);
      for(int h=0;h<kNg;++h){
        const long k=long(i)-(h-kG);
        if(!(k&1)&&k>=0&&k/2<long(sy.size()))z+=g[h]*sy[k/2];
      }
      double im=normal(rng), re=normal(rng);
      z+=cd(re,im)*noise;
      r[i]=cf(z);
      max_sample=std::max(max_sample,double(std::abs(r[i])));
      assert(finite608(cd(r[i]))&&std::abs(r[i])<12);
    }
    auto est=[&](bool trace,long ka,const Cir* prior){
      trace608=trace;
      std::vector<cd> ss(sy.begin()+ka,sy.begin()+ka+112);
      std::vector<uint8_t> va(112,0);
      for(int k=0;k<valid_n;++k)va[k+(112-valid_n)/2]=1;
      const Cir c=estimate_cir(r,0,ka,ss,va,prior,double(ka+56));
      return c;
    };
    auto same=[](const Cir& a,const Cir& b){
      return a.ok==b.ok&&a.base==b.base&&a.kc==b.kc&&a.nvar==b.nvar&&a.g==b.g;
    };
    auto check_est=[&](long ka,const Cir* prior){
      auto b=est(false,ka,prior);auto c=est(true,ka,prior);++ests;++pairs;
      assert(same(b,c));
      if(!c.ok){++est_reject;if(valid_n==12)++sparse_reject;else ++est_hpd;}
      else{
        assert(std::isfinite(c.nvar)&&c.nvar>=1e-5);
        for(const auto& v:c.g){assert(finite608(v));max_g=std::max(max_g,std::abs(v));}
        min_nv=std::min(min_nv,c.nvar);max_nv=std::max(max_nv,c.nvar);++estfinite;
      }
      return c;
    };
    auto a=check_est(16,nullptr);
    auto b=check_est(176,a.ok?&a:nullptr);
    if(!a.ok||!b.ok){++na;continue;}
    for(double t:{0.,.125,.25,.375,.5,.625,.75,.875,1.}){
      const auto gi=cir_interp(a,b,0,t);
      const double nv=(1-t)*a.nvar+t*b.nvar;
      trace608=false;auto d0=design_dfe(gi,nv);
      trace608=true;auto d1=design_dfe(gi,nv);
      ++pairs;++designs;
      assert(d0.ok==d1.ok&&d0.beta==d1.beta&&d0.f==d1.f&&d0.b==d1.b);
      if(!d1.ok)++dferej;
      else{
        assert(std::isfinite(d1.beta)&&d1.beta>=1e-4&&d1.beta<=.99999);
        for(const auto& v:d1.f)assert(finite608(v));
        for(const auto& v:d1.b)assert(finite608(v));
        min_beta=std::min(min_beta,d1.beta);max_beta=std::max(max_beta,d1.beta);
        ++dfefinite;
      }
    }
  }
  std::cout<<"UNITS "<<units<<" PAIRS "<<pairs<<" EST "<<ests<<" EST_SUCCESS "<<estfinite
    <<" EST_REJECT "<<est_reject<<" SPARSE "<<sparse_reject<<" OTHER "<<est_hpd
    <<" DFE "<<designs<<" DFE_SUCCESS "<<dfefinite<<" DFE_REJECT "<<dferej<<" NO_INTERP "<<na
    <<" max_sample "<<max_sample<<" min_nv "<<min_nv<<" max_nv "<<max_nv<<" max_g "<<max_g
    <<" beta "<<min_beta<<" "<<max_beta<<"\n";
  for(int k=0;k<2;++k)std::cout<<"HPD "<<k<<" calls "<<tr608[k].calls<<" failed "<<tr608[k].failures
    <<" nonfinite "<<tr608[k].bad<<" min_pivot "<<tr608[k].min_pivot<<" max_diag "<<tr608[k].max_diag<<"\n";
  assert(units==540&&ests==1080&&pairs==ests+designs);
}
'''
    u=out/'unit608.cpp';u.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),str(u),
        *map(str,sorted(f for f in src.glob('*.cpp') if f.name!='appc_rx.cpp')),'-o',str(out/'unit608')],check=True)
    subprocess.run([str(out/'unit608')],check=True)
if __name__=='__main__':main()
