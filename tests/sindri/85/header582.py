"""582: independent initial header known-only training, held dibits.

Offline diagnostic only, on copied 557/560/561 source. Native sync timing
origin (before header decode); no mode or A/B word influences fit. Compare
fixed sync forecast vs known prefix/suffix local bracket on identical guarded
held rows. Wrong-phase and actual truncated support controls are diagnostic.
"""
import argparse,json,os,subprocess
from pathlib import Path
import physical560 as b
import pilot561 as p
from eom555 import replace_once

CPP=r'''
// Exactly guard every span by six half-symbol samples on both sides;
// no use of samples that touch surrounding unknown symbols in this model.
double raw582(const std::vector<cf>& r,long pk,int base,
       const std::vector<cd>& k,const std::vector<cd>& g,cd phase=cd(1)) {
  if(g.size()!=13)return -100;
  long lo=2*pk+base+6,hi=2*(pk+long(k.size())-1)+base-6;
  if(lo<0||hi>=long(r.size())||hi<lo)return -100;
  double yy=0,ee=0;
  for(long n=lo;n<=hi;++n){
    cd z(0);
    for(int i=0;i<13;++i){
      long t=n-base-(i-6);
      if(t%2==0)z+=g[i]*k.at(size_t(t/2-pk));
    }
    cd y(r[size_t(n)]);yy+=std::norm(y);ee+=std::norm(y-phase*z);
  }
  return yy>0&&std::isfinite(ee)?std::max(-100.,1-ee/yy):-100.;
}
bool full582(const std::vector<cf>& r,long pk,int base,int ns) {
  return 2*pk+base+6>=0 && 2*(pk+ns-1)+base-6<long(r.size());
}
void header582(const std::vector<cf>& r,long ks,int off,long stamp) {
  static const auto sync=psk_seq(std::vector<uint8_t>(kSyncSyms.begin(),kSyncSyms.end()));
  static const std::vector<cd> st(sync.begin(),sync.begin()+92),sv(sync.begin()+92,sync.end());
  // Derive fixed spans from native format, ASSERT identical for all modes.
  static const auto mb=psk_seq(mode_block(Mode{Rate::R6400,Intlv::S}));
  static const std::vector<cd> head(mb.begin(),mb.begin()+32),tail(mb.end()-32,mb.end());
  static const std::vector<cd> ht(head.begin(),head.begin()+20),hv(head.begin()+20,head.end());
  static const std::vector<cd> tt(tail.begin()+12,tail.end()),tv(tail.begin(),tail.begin()+12);
  const long kh=ks+kSyncLen,kt=kh+71;
  int lag=off;double tf=-1;std::vector<cd> sg;
  for(int d=-6;d<=6;++d){
    if(!full582(r,ks,off+d,92))continue;
    std::vector<cd> g;double v=probe_fit(r,ks,off+d,st,&g);
    if(!g.empty()&&v>tf){tf=v;lag=off+d;sg=g;}
  }
  // All candidate observations require complete support on the same grid.
  if(sg.empty()||!full582(r,ks+92,lag,92)||!full582(r,kh,lag,103)){
    std::fprintf(stderr,"H582 %ld missing\n",stamp);return;
  }
  std::vector<cd> hg,tg;
  double hfit=probe_fit(r,kh,lag,ht,&hg),tfit=probe_fit(r,kt+12,lag,tt,&tg);
  double sc=raw582(r,ks+92,lag,sv,sg);
  double sh=raw582(r,kh,lag,head,sg),ss=raw582(r,kt,lag,tail,sg);
  double hc=raw582(r,kh+20,lag,hv,hg),tc=raw582(r,kt,lag,tv,tg);
  // Separate validation gates: sync-only prediction must transfer to both
  // fixed header spans; bracket fit must predict held sync and local held
  // fixed spans. No timing or gain selection on a held dibit.
  bool gate0=std::min({tf,sc,sh,ss})>=.4;
  bool gate1=std::min({tf,sc,hfit,tfit,hc,tc})>=.4 && hg.size()==13 && tg.size()==13;
  std::fprintf(stderr,"H582 %ld %d %.8g %.8g %.8g %.8g %.8g %.8g %.8g %.8g %d %d",
   stamp,lag-off,tf,sc,sh,ss,hfit,tfit,hc,tc,int(gate0),int(gate1));
  // Missing-control: truncate raw sample vector immediately before tail.
  // The full-header availability predicate must reject it without a score.
  auto cut=r;cut.resize(size_t(2*kt+lag));
  std::fprintf(stderr," %d",int(full582(cut,kh,lag,103)));
  for(int arm=0;arm<2;++arm){
    for(int phase:{0,-15,15,90,-90,180}){
      std::vector<std::string> valid;
      double best=-1e9;std::string bestm="-";
      for(int rr=1;rr<=6;++rr)for(int ii=1;ii<=6;++ii){
        Mode m{Rate(rr),Intlv(ii)};if(!mode_valid(m))continue;
        auto k=psk_seq(mode_block(m));
        if(!std::equal(head.begin(),head.end(),k.begin())||
           !std::equal(tail.begin(),tail.end(),k.end()-32))std::abort();
        double v=1;cd ph=std::polar(1.,phase*std::acos(-1.)/180.);
        for(int j=0;j<3;++j){
          int off=32+13*j;
          std::vector<cd> q(k.begin()+off,k.begin()+off+13),g=sg;
          if(arm&&hg.size()==13&&tg.size()==13){
            // Channel interpolation at each dibit center, relative to
            // fixed fit anchor centers 9.5 and 92.5 in mode-block symbols.
            double a=(off+6.-9.5)/83.;
            for(int u=0;u<13;++u)g[u]=(1-a)*hg[u]+a*tg[u];
          }
          v=std::min(v,raw582(r,kh+off,lag,q,g,ph));
        }
        if(v>best){best=v;bestm=mode_name(m);}
        if((arm?gate1:gate0)&&v>=.4)valid.push_back(mode_name(m));
      }
      std::fprintf(stderr," %s:%.8g:",bestm.c_str(),best);
      if(valid.empty())std::fprintf(stderr,"-");
      else for(size_t i=0;i<valid.size();++i)std::fprintf(stderr,"%s%s",i?",":"",valid[i].c_str());
    }
  }
  std::fprintf(stderr,"\n");
}
'''
def build(root,out):
    p.build(root,out)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=replace_once(f.read_text(),'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    # Before restart/native mode training. Native refined sync is independent
    # of the header; use the full offline r only, no read mutation.
    s=replace_once(s,'    Mode override_mode;','    if(!read && std::getenv("SINDRI_H582")) header582(r,k_sync,int(ref_off),long(std::llround(double(origin+n0)*rate/kFs)));\n    Mode override_mode;')
    f.write_text(s)
    # Explicit non-standard transmitter stress, disabled in normal fixtures.
    # Rotate only the three data-bearing initial header dibits before native
    # pulse shaping; all fixed spans/payload/probes stay as for intended 6400S.
    f=src/'appc_tx.cpp'
    s=replace_once(f.read_text(),'  for (uint8_t s : mb) out.push_back(psk8(s));',
      '''  for (size_t i=0;i<mb.size();++i) {
        int d=0;
        if(m.rate==Rate::R6400 && i>=32 && i<71 && std::getenv("SINDRI_H582_STEP"))
            d=std::atoi(std::getenv("SINDRI_H582_STEP"));
        out.push_back(psk8((mb[i]+d)&7));
      }''')
    f.write_text('#include <cstdlib>\n'+s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread','-I'+str(src),
      '-I'+str(root/'third_party/m110-modem/src'),*map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def parse(l):
    x=l.split();stamp=int(x[1])
    if len(x)==3:return dict(stamp=stamp,missing=True)
    assert len(x)==26,(len(x),l)
    lag=int(x[2]);metrics=list(map(float,x[3:11]));gates=list(map(int,x[11:13]));missing=int(x[13])
    assert not missing
    arms=[]
    for a in range(2):
        modes=[]
        for tok in x[14+a*6:20+a*6]:
            first,score,qual=tok.split(':');modes.append(dict(best=first,min=float(score),qual=[] if qual=='-' else qual.split(',')))
        arms.append(modes)
    return dict(stamp=stamp,lag=lag,metrics=metrics,gates=gates,arms=arms,missing=False)

def aliases():
    # Independently enumerate documented native d_values / qpsk_map coding.
    names=('3200','4800','6400','8000','9600','12800')
    ints=('US','VS','S','M','L','VL')
    modes={r+i:tuple((0,2,6,4)[2*((rc+1)>>j&1)+((ic+1)>>j&1)]
                   for j in (2,1,0)) for rc,r in enumerate(names)
           for ic,i in enumerate(ints) if rc<5 or ic==0}
    inv={v:k for k,v in modes.items()}
    assert len(modes)==len(inv)==31
    a={d:{k:inv.get(tuple((x+d)%8 for x in v))
          for k,v in modes.items()} for d in (2,4,6)}
    assert [sum(v is not None for v in a[d].values()) for d in (2,4,6)]==[26,26,26]
    assert [a[d]['6400S'] for d in (2,4,6)]==['6400M','8000M','8000S']
    return a

def summarize(out):
    aliases()
    for path in sorted(out.glob('*.trace')):
        case=truth=None;rows={}
        def finish():
            if case is None:return
            # Truth join used only by scorer. Same-start replay duplicates are
            # identical because the header hook runs before mode-dependent code.
            first=[v for k,v in rows.items() if abs(k-2400)<480]
            next_=[v for k,v in rows.items() if abs(k-truth[1])<480]
            other=[v for k,v in rows.items() if abs(k-2400)>=480 and abs(k-truth[1])>=480]
            print(json.dumps(dict(tag=path.stem,case=case,truth=truth,initial=first,following=next_,other=other)),flush=True)
        for l in path.read_text().splitlines():
            if l.startswith('CASE '):
                finish();case=l.split()[1:];truth=None;rows={}
            elif l.startswith('TR560 '):truth=list(map(int,l.split()[1:]))
            elif l.startswith('H582 '):
                v=parse(l);k=v['stamp']
                if k in rows:assert rows[k]==v,(case,k)
                rows[k]=v
        finish()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--phase',choices=('run','phase-controls','summarize'),required=True)
    a=ap.parse_args();out=a.out.resolve();root=a.root.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='summarize':summarize(out);return
    build(root,out);os.environ['SINDRI_H582']='1'
    if a.phase=='phase-controls':
        # Fresh paired waveform stress; actual symbol steps +90 and 180 deg
        # before modulation, not receiver phase perturbations. Twin payloads
        # and channel realization paired within each seed; separate from 582 main.
        for i,ch in enumerate(('awgn','poor')):
            seed=5821001+100*i
            for d in (0,2,4):
                os.environ['SINDRI_H582_STEP']=str(d)
                os.environ.pop('SINDRI_NULL_NEXT',None)
                b.run(out,f'step-{ch}-{d}',seed,36,'3200',ch,'boundary',seed,True,1)
        return
    os.environ.pop('SINDRI_H582_STEP',None)
    # 8 fresh twin groups. Different from 577–581; actual next headers
    # alternate 3200S/6400S, including 3200S incomplete decoy and null.
    for i,(ch,fam,edge) in enumerate((('awgn','3200','quietblock'),('awgn','6400','boundary'),
        ('awgn','decoy','boundary'),('awgn','decoy','quietblock'),('poor','3200','boundary'),
        ('poor','6400','quietblock'),('poor','decoy','boundary'),('poor','decoy','quietblock'))):
        if i in (3,7):os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        seed=5820001+i*100
        b.run(out,f'f-{ch}-{i}',seed,36,fam,ch,edge,seed,True,1)

if __name__=='__main__':main()
