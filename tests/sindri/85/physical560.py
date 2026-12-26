"""Offline endpoint geometry and history-only physical hypothesis diagnostic.

No delivery or acquisition changes. Run targeted residual replay and a small
disjoint true-terminal/longer-prefix twin panel. Fit the known probe channel
only before the boundary. For new-sync candidates fit only the first half of
sync, evaluate the other half and fixed mode-header spans. A magnitude-only
score is reported as an ablation, not a strict fixed-gain forecast. All
synthetic payload truth, join location and known extent stay in the scorer.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
from boundary557 import build as build557
from eom555 import replace_once

# Existing 0.40 probe presence floor; freeze before inspecting new results.
FLOOR = 0.40
CPP = r'''
// Physical evidence only. This function does not mutate a detection or RX state.
// Score the fixed earlier-fit channel without refitting any held samples.
struct Match560 { double fixed=-100, coherence=0; };
Match560 match560(const std::vector<cf>& r,long pk,int base,
                  const std::vector<cd>& known,const std::vector<cd>& g) {
  constexpr int G=6;
  cd dot(0); double xx=0, yy=0, err=0;
  size_t count=0;
  for(long n=2*pk+base+G;n<=2*(pk+long(known.size())-1)+base-G;++n) {
    if(n<0||n>=long(r.size())) return {};
    cd p(0);
    for(int i=0;i<int(g.size());++i) {
      long t=n-base-(i-G);
      if(t&1) continue;
      long jj=t/2-pk;
      if(jj>=0&&jj<long(known.size()))p+=g[i]*known[size_t(jj)];
    }
    cd y(r[size_t(n)]);
    dot+=std::conj(p)*y; xx+=std::norm(p); yy+=std::norm(y); err+=std::norm(y-p);
    ++count;
  }
  if(count<26||xx<=0||yy<=0||!std::isfinite(err))return {};
  return {std::max(-100.,1-err/yy),std::norm(dot)/(xx*yy)};
}
void physical560(const std::vector<cf>& r,const std::vector<FrameRec>& frames,
                 const std::vector<Detection>& dets,const Mode& m,long start2,
                 size_t block,int fpb) {
  // Scope to first two blocks of 6400S, well before the 72-frame mode insertion.
  const size_t nf=block*size_t(fpb);
  if(nf<2||nf>frames.size()||nf+3>=size_t(kFramesPerSuper))return;
  const auto& older=frames[nf-2]; const auto& last=frames[nf-1];
  if(older.probe.size()!=kProbeLen||last.probe.size()!=kProbeLen)return;
  // Prior-only validation: older probe forecasts final observed pre-boundary probe.
  std::vector<cd> gh,g; double oh=probe_fit(r,older.pk,older.pbase,older.probe,&gh);
  auto history=match560(r,last.pk,older.pbase,last.probe,gh);
  double lf=probe_fit(r,last.pk,last.pbase,last.probe,&g);
  const long boundary=last.pk+long(last.probe.size());
  const long nboundary=start2+boundary*kSps+2*last.pbase;
  std::vector<Match560> continuation;
  for(size_t i=0;i<3;++i) {
    long pk=boundary+long(i)*kFrameLen+kDataLen;
    continuation.push_back(match560(r,pk,last.pbase,probe_seq(probe_sign(m,int(nf+i+1))),g));
  }
  // Search only existing raw detector peaks within +-64 symbols of predicted
  // physical boundary. Refine lag on first sync half only, then freeze.
  static const auto full=psk_seq(std::vector<uint8_t>(kSyncSyms.begin(),kSyncSyms.end()));
  static const std::vector<cd> train(full.begin(),full.begin()+kSyncLen/2);
  static const std::vector<cd> held(full.begin()+kSyncLen/2,full.end());
  const auto mb=psk_seq(mode_block(m));
  const std::vector<cd> head(mb.begin(),mb.begin()+32),tail(mb.end()-32,mb.end());
  double best=-1,peak=0; long bestpk=0,bestn=-1; int bestbase=0;
  std::vector<cd> bestg;
  for(const auto& d:dets) {
    if(std::abs(d.n-nboundary)>64*kSps)continue;
    long pk=(d.n-start2)/kSps;
    int base=int(std::lround((d.n-start2)/2.0))-2*int(pk);
    for(int shift=-6;shift<=6;++shift) {
      std::vector<cd> q;
      double val=probe_fit(r,pk,base+shift,train,&q);
      if(q.empty()||val<=best)continue;
      best=val;bestpk=pk;bestbase=base+shift;bestg=q;peak=d.metric;
      bestn=start2+pk*kSps+2*bestbase;
    }
  }
  Match560 hs,hh,ht;
  if(best>=0) {
    hs=match560(r,bestpk+kSyncLen/2,bestbase,held,bestg);
    hh=match560(r,bestpk+kSyncLen,bestbase,head,bestg);
    ht=match560(r,bestpk+kSyncLen+kModeBlockLen-32,bestbase,tail,bestg);
  }
  // Diagnostic: compare selected physical B block against A processed extent
  // and score independent alternatives using fixed, prior-only gain.
  std::fprintf(stderr,"PH560 %zu %ld %d %d %.8g %.8g %.8g %.8g",block,nboundary,
    older.pbase,last.pbase,oh,lf,history.fixed,history.coherence);
  for(const auto& q:continuation)std::fprintf(stderr," %.8g %.8g",q.fixed,q.coherence);
  std::fprintf(stderr," %ld %.8g %.8g %.8g %.8g %.8g %.8g %.8g %.8g\n",
    bestn,peak,best,hs.fixed,hs.coherence,hh.fixed,hh.coherence,ht.fixed,ht.coherence);
}
'''
def build(root, out):
    build557(root, out)
    work=out/'source'
    src=work/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp'
    s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'      if (takeB) {',r'''      if (!read && std::getenv("SINDRI_PH560") && cfg.variant==0 &&
          m.rate==Rate::R6400 && m.intlv==Intlv::S) {
        std::fprintf(stderr,"EX560 %ld %d %zu %zu %zu %ld %ld %d %ld %ld\n",
          bu.start_sample,int(cfg.research_skip_start==bu.start_sample),
          frames.size(),bu.blocks.size(),blocksB.size(),eom_at,eomB,int(takeB),
          n0+(k-k_sync)*kSps+2*slip_t2,slip_t2);
        for(size_t b=1;b<=2;++b)
          physical560(r,frames,dets,m,start2,b,fpb);
      }
      if (takeB) {''')
    f.write_text(s)
    f=work/'paired.cpp'
    s=f.read_text()
    # Limit physical diagnostic to one policy: identical first-lock waveform
    # evidence is not three independent observations. Prior comparator stock.
    s=replace_once(s,'  for (int arm = start; arm <= 1; ++arm) {','  for (int arm = start; arm <= (std::getenv("SINDRI_PH560") ? -1 : 1); ++arm) {')
    s=replace_once(s,'    const auto cpu_start = std::clock();',r'''    if (std::getenv("SINDRI_PH560")) {
      const Mode mode{Rate::R6400,Intlv::S};
      const size_t nb=info_bits_per_block(mode);
      std::fprintf(stderr,"TR560 %zu %zu\n",(first.size()*8+32+nb-1)/nb,join);
    }
    const auto cpu_start = std::clock();''')
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

# Replay only the six unresolved seeds, preserving prior generator order.
RESIDUALS = (
 ('5561001',5561001,5561001,'quiet64',False),
 ('5561102',5561101,5561102,'quietblock',False),
 ('5561202',5561201,5561202,'boundary',False),
 ('5571002',5571001,5571002,'quiet64',False),
 ('5571201',5571201,5571201,'quietblock',True),
 ('5571202',5571201,5571202,'quietblock',True),
)

def run(out,tag,seed,snr,family,channel,edge,target,twin,trials):
    env=dict(os.environ,SINDRI_EOM_TRACE='1',SINDRI_TRIALS=str(trials),
             SINDRI_EDGE=edge,SINDRI_CHANNEL=channel,SINDRI_PH560='1',
             SINDRI_CONTINUATION='1',SINDRI_557='1',SINDRI_TARGET=str(target))
    for x in ('SINDRI_DENSE','SINDRI_REPAIR','SINDRI_TWIN'):
        env.pop(x,None)
    if twin:env['SINDRI_TWIN']='1'
    with (out/f'{tag}.jsonl').open('w') as f,(out/f'{tag}.trace').open('w') as t:
        subprocess.run([out/'paired',str(snr),str(seed),family],env=env,stdout=f,stderr=t,check=True)
    print(tag,'complete',flush=True)

def classify(probe):
    # Strict gain forecast; secondary coherence-only ablation.
    a=list(map(float,probe.split()[1:]))
    assert len(a)==23,len(a)
    b,n,older,last,oh,lf,h,hc,*q=a
    cont=q[:6:2]; cont_c=q[1:6:2]
    sn,peak,fit,sh,shc,hh,hhc,th,thc=q[6:]
    def side(hist,items,header):
        # Require preceding calibration and at least two held known probes.
        c=hist>=FLOOR and lf>=FLOOR and sum(x>=FLOOR for x in items)>=2
        s=sn>=0 and min(header)>=FLOOR
        return 'continue' if c and not s else 'sync' if s and not c else 'conflict' if c else 'unknown'
    return {'block':int(b),'boundary':int(n),'timing_change':int(last-older),
            'history':h,'history_coh':hc,'cont':cont,'cont_coh':cont_c,
            'sync_offset':None if sn<0 else int(sn-n),'sync':[sh,hh,th],
            'sync_coh':[shc,hhc,thc],'strict':side(h,cont,[sh,hh,th]),
            'coherence':side(hc,cont_c,[shc,hhc,thc])}

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=truth=ex=None; base={}; seen={}
        for ln in path.read_text().splitlines():
            tok=ln.split()
            if not tok:continue
            if tok[0]=='CASE':
                case=tok[1:]; truth=ex=None;base={};seen={}
            elif tok[0]=='TR560':
                truth=list(map(int,tok[1:]))
            elif tok[0]=='EX560':
                ex=list(map(int,tok[1:]))
            elif tok[0]=='PH560':
                p=classify(ln)
                # First observed 6400S original candidate (not a following burst).
                # The replay is same-start, explicitly identified by RX.
                if ex[0]>=truth[1]-480: continue
                if ex[1]==0 and not base: base['start']=ex[0]
                if ex[0]!=base.get('start'): continue
                key=(ex[0],ex[1],p['block'])
                if key in seen:
                    assert seen[key]==p, (case,key)
                    continue
                seen[key]=p
                print(json.dumps({'tag':path.stem,'case':case,'truth':truth,'extent':ex,'p':p}),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--phase',choices=['residual','fresh','summarize'],required=True)
    a=p.parse_args();out=a.out.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists(): out.mkdir(parents=True);build(a.root.resolve(),out)
    if a.phase=='residual':
        for tag,s,t,edge,twin in RESIDUALS:
            run(out,tag,s,36,'3200','poor',edge,t,twin,2)
    else:
        # Frozen 16 disjoint waveforms: exact-prefix twins; AWGN and Poor;
        # same/mixed rate, boundary, and truncated modulated decoy.
        for i,ch in enumerate(('awgn','poor')):
            for j,(family,edge) in enumerate((('3200','quietblock'),('6400','quietblock'),
                                              ('3200','boundary'),('decoy','boundary'))):
                seed=5600001+1000*i+100*j
                run(out,f'fresh-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)
if __name__=='__main__':main()
