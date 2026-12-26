"""Read-only B-pass segment success, fallback and variance accounting.
Trace every stage carried to the actual decoded B frame; compare native
frame sigma2 with per-symbol mean and known-probe forecast (589).
No changed native decisions, equalizer, SNR, LLRs or guards.
"""
import argparse,json,os,subprocess
from collections import Counter
from pathlib import Path
import spatial589 as sp
import quality586 as p
import physical560 as b
from eom555 import replace_once

def build(root,out):
    sp.build(root,out)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=replace_once(f.read_text(),'struct FrameRec {',r'''
struct Dfe591 {
  unsigned skip=0, fail=0, planned=0, attempted=0, ok=0, prior=0, skipped_symbols=0;
  double input_sigma=0, native_sigma=0, effective_mean=0, unrounded_sum=0, min_nv=1e300, max_nv=0;
  size_t input_s2=0, output_s2=0;
};
struct FrameRec {
  std::vector<Dfe591> dfe591;
''')
    s=replace_once(s,'    est.emplace_back();','    est.emplace_back();\n    prior591.push_back(0);')
    s=replace_once(s,'    if (!est[p].ok && prior) {','    if (!est[p].ok && prior) {\n      prior591[p]=1;')
    s=replace_once(s,'  std::vector<Cir> est;','  std::vector<Cir> est;\n  std::vector<int> prior591;')
    s=replace_once(s,'    if (!a.ok || !b.ok || fr.slipped) return;  // keep the first-pass output',r'''
    bool trace591=std::getenv("SINDRI_DFE591")!=nullptr;
    Dfe591 tr591;
    tr591.skip=(a.ok?0u:1u)|(b.ok?0u:2u)|(fr.slipped?4u:0u);
    tr591.prior=unsigned(prior591[j])|(unsigned(prior591[j+1])<<1);
    tr591.planned=(kDataLen+kSegLen-1)/kSegLen;
    tr591.input_sigma=fr.sigma2;tr591.input_s2=fr.s2.size();
    auto snapshot591=[&] {
      if(!trace591)return;
      tr591.native_sigma=fr.sigma2;tr591.output_s2=fr.s2.size();
      if(fr.s2.empty())tr591.effective_mean=fr.sigma2;
      else {
        if(fr.s2.size()!=size_t(kDataLen))std::abort();
        for(float v:fr.s2)tr591.effective_mean+=double(v)/kDataLen;
      }
      fr.dfe591.push_back(tr591);
    };
    if (!a.ok || !b.ok || fr.slipped) {snapshot591();return;}  // keep the first-pass output''')
    s=replace_once(s,'      if (!dz.ok) continue;',r'''
      if(trace591) {
        ++tr591.attempted;
        tr591.min_nv=std::min(tr591.min_nv,nv);tr591.max_nv=std::max(tr591.max_nv,nv);
        if(dz.ok)++tr591.ok;
        else {
          tr591.fail|=1u<<unsigned(s0/kSegLen);
          tr591.skipped_symbols+=unsigned(std::min(kDataLen,s0+kSegLen)-s0);
        }
      }
      if (!dz.ok) continue;''')
    s=replace_once(s,'    fr.sigma2 = s2sum / kDataLen;',r'''
    fr.sigma2 = s2sum / kDataLen;
    tr591.unrounded_sum=s2sum;
    snapshot591();''')
    # Use exact same B-frame association and independent soft mass
    # recomputation as 589. Include all stages recorded on that frame.
    s=replace_once(s,'        std::fprintf(stderr,"SP589 %ld',r'''
        if(std::getenv("SINDRI_DFE591")) {
            if(fr.dfe591.empty())std::abort();
            for(size_t it=0;it<fr.dfe591.size();++it) {
                const auto& d=fr.dfe591[it];
                if(!d.skip && (d.attempted!=d.planned||d.attempted!=d.ok+unsigned(__builtin_popcount(d.fail))))std::abort();
                if(!d.skip && std::abs(d.effective_mean-d.native_sigma-double(d.skipped_symbols)/kDataLen)>1e-5*std::max(1.,d.effective_mean))std::abort();
                if(d.skip && (d.input_sigma!=d.native_sigma||d.input_s2!=d.output_s2))std::abort();
                std::fprintf(stderr,"DFE591 %ld %d %zu %d %zu %u %u %u %u %u %u %u %zu %zu %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
                    start,int(replay),f0/size_t(fpb),f,it,d.skip,d.prior,d.planned,d.attempted,d.ok,d.fail,d.skipped_symbols,
                    d.input_s2,d.output_s2,d.input_sigma,d.native_sigma,d.effective_mean,d.unrounded_sum,
                    d.min_nv,d.max_nv,bad,mass);
            }
        }
        std::fprintf(stderr,"SP589 %ld''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup();os.environ['SINDRI_Q586']='1';os.environ['SINDRI_SP589']='1';os.environ['SINDRI_DFE591']='1'
    for seed,fam,edge,null,tag in ((5821101,'3200','boundary',False,'audit-5821101'),
                                  (5840301,'decoy','quietblock',True,'audit-5840301'),
                                  (5860101,'6400','quietblock',False,'control-5860101-diagnostic')):
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        b.run(out,tag,seed,36,fam,'poor',edge,seed,True,1)
    for i,(snr,ch,fam,edge,null) in enumerate((
        (36,'poor','6400','quietblock',False),(36,'poor','decoy','quietblock',True),
        (36,'awgn','3200','boundary',False),(30,'poor','3200','quiet64',False))):
        seed=5910001+100*i
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for name in ('off','on'):
            os.environ.pop('SINDRI_DFE591',None)
            if name=='on':os.environ['SINDRI_DFE591']='1'
            b.run(out,f'fresh-{seed}-{name}',seed,snr,fam,ch,edge,seed,True,1)

def summarize(out,baseline=None):
    for f in sorted(out.glob('fresh-*-off.jsonl')):
        assert len(p.rows(f))==len(p.rows(out/f.name.replace('-off','-on')))==2
        assert p.rows(f)==p.rows(out/f.name.replace('-off','-on')),f
    overall=Counter()
    for f in sorted(out.glob('*.trace')):
        if '-off' in f.stem:continue
        if baseline and ('audit-' in f.stem or 'control-' in f.stem):
            assert p.rows(out/(f.stem+'.jsonl'))==p.rows(baseline/(f.stem+'.jsonl')),f
        case=None;frames={};blocks=[]
        def close():
            if not frames:return
            assert len(frames)==9,(f.name,case,len(frames))
            rr=list(frames.values())
            assert all(len(x['stages'])==3 for x in rr), (f.name,case)
            stages=[d for x in rr for d in x['stages']]
            c=Counter(stage_frames=len(stages),skips=sum(d['skip']!=0 for d in stages),
                      prior_fallbacks=sum(d['prior']!=0 for d in stages),
                      attempted=sum(d['attempted'] for d in stages),failed=sum(d['attempted']-d['ok'] for d in stages))
            overall.update(c)
            mass=sum(x['mass']for x in rr);bad=sum(x['bad']for x in rr)
            failure=[x for x in rr if any(d['skip'] or d['fail'] for d in x['stages'])]
            print(json.dumps(dict(file=f.stem,case=case,start=rr[0]['start'],replay=rr[0]['replay'],block=rr[0]['block'],
                 soft=bad/mass if mass else None,counts=dict(c),failed_frame_bad_share=sum(x['bad']for x in failure)/bad if bad else None,
                 maximum_sigma_mean_diff=max(abs(d['sigma']-d['mean'])for d in stages),frames=rr),sort_keys=True))
            frames.clear()
        for line in f.read_text().splitlines():
            z=line.split()
            if not z:continue
            if z[0]=='CASE':
                close();case=tuple(z[1:])
            elif z[0]=='DFE591':
                start,replay,block,j,it,skip,prior,planned,attempted,ok,fail,nskip,ins,outs=map(int,z[1:15])
                input_sigma,sigma,mean,s2sum,min_nv,max_nv,bad,mass=map(float,z[15:])
                if j==0 and it==0:close()
                a=frames.setdefault(j,dict(start=start,replay=replay,block=block,j=j,bad=bad,mass=mass,stages=[]))
                assert (a['start'],a['replay'],a['block'],a['bad'],a['mass'])==(start,replay,block,bad,mass)
                assert it==len(a['stages'])
                a['stages'].append(dict(it=it,skip=skip,prior=prior,planned=planned,attempted=attempted,ok=ok,fail=fail,nskip=nskip,ins=ins,outs=outs,input_sigma=input_sigma,sigma=sigma,mean=mean,s2sum=s2sum,min_nv=min_nv,max_nv=max_nv))
            elif z[0]=='SP589':
                j=int(z[4]);a=frames[j];assert (a['start'],a['replay'],a['block'])==tuple(map(int,z[1:4]))
                assert abs(a['stages'][-1]['sigma']-float(z[9]))<1e-12
                a.update(available=int(z[12]),earlier=float(z[13]),held=float(z[14]),coherence=float(z[15]))
        close()
    print(json.dumps(dict(overall=dict(overall))))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--phase',choices=('run','summarize'),required=True);ap.add_argument('--baseline',type=Path)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),out);run(out)
    else:summarize(out,a.baseline)
if __name__=='__main__':main()
