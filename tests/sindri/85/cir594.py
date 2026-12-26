"""First B-stage CIR and feedback attribution on public synthetic twins.
Native baseline (cubic/default) plus separate first-stage-only offline
linear, pilot-only training, and frozen input-A feedback ablations. None is
an admission candidate. No truth enters the receiver. Keep all quality guards.
"""
import argparse,json,os,shutil,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
import hashlib
import stage592 as prev
import quality586 as p
import physical560 as b
from eom555 import replace_once as r

def build(root,out,prepared):
    if prepared:
        shutil.copytree(prepared/'source',out/'source')
    else:
        prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp'
    s=r(f.read_text(),'struct Dfe591 {',r'''
struct Seg594 {
  unsigned cubic=0,designed=0,changed=0,terms=0;
  double diff=0,linear=0,energy=0,beta=0,ff=0,fb=0,delta=0;
};
struct Dfe591 {
  std::vector<Seg594> segments594;
  unsigned leftknown594=0,rightknown594=0,leftpilot594=0,rightpilot594=0;
''')
    s=r(s,'long sync, int base, bool debug, bool cubic)', 'long sync, int base, bool debug, bool cubic, bool first)')
    s=r(s,'dbg(debug), cubic_ok(cubic) {',r'''dbg(debug), cubic_ok(cubic), first594(first && m.rate==Rate::R6400 && m.intlv==Intlv::S) {
    if(first594) {
      if(const char* arm=std::getenv("SINDRI_594_ARM"))arm594=arm;
      if(arm594=="linear")cubic_ok=false;
      if(arm594!=""&&arm594!="linear"&&arm594!="pilot"&&arm594!="fixed")std::abort();
      trace594=std::getenv("SINDRI_CIR594")!=nullptr;
    }
''')
    s=r(s,'    for (size_t i = 0; i < pre.size(); ++i) hat[k_sync + long(i)] = pre[i];',r'''
    for (size_t i = 0; i < pre.size(); ++i) hat[k_sync + long(i)] = pre[i];
    if(trace594||arm594=="fixed")hatA594=hat;
''')
    s=r(s,'    prior591.push_back(0);','    prior591.push_back(0);\n    known594.push_back(0);pilot594.push_back(0);')
    s=r(s,'      if (!fr.lost) known.push_back({fr.k0, &fr.dec});','      if (!fr.lost && arm594!="pilot") known.push_back({fr.k0, &fr.dec});')
    s=r(s,'    if (p < F && !frames[p].lost) known.push_back({frames[p].k0, &frames[p].dec});',r'''
    if(trace594) {
      std::vector<cd> ss;std::vector<uint8_t> vv;
      // The first entry is the known sync/header or mini-probe, never DD.
      window(ka,kb,{known.front()},ss,vv);
      for(auto x:vv)pilot594[p]+=x;
    }
    if (p < F && !frames[p].lost && arm594!="pilot") known.push_back({frames[p].k0, &frames[p].dec});''')
    s=r(s,'    window(ka, kb, known, syms, valid);', '    window(ka, kb, known, syms, valid);\n    if(trace594)for(auto x:valid)known594[p]+=x;')
    s=r(s,'    hat.erase(hat.begin(), hat.lower_bound(fr.k0 - kNb));',r'''
    hat.erase(hat.begin(), hat.lower_bound(fr.k0 - kNb));
    if(trace594||arm594=="fixed")hatA594.erase(hatA594.begin(),hatA594.lower_bound(fr.k0-kNb));
''')
    s=r(s,'      for (size_t i = 0; i < pf.probe.size(); ++i) hat[pf.pk + long(i)] = pf.probe[i];',r'''
      for (size_t i = 0; i < pf.probe.size(); ++i) {
        hat[pf.pk+long(i)]=pf.probe[i];
        if(trace594||arm594=="fixed")hatA594[pf.pk+long(i)]=pf.probe[i];
      }''')
    s=r(s,'    Dfe591 tr591;',r'''
    Dfe591 tr591;
    if(trace594) {
      tr591.leftknown594=known594[j];tr591.rightknown594=known594[j+1];
      tr591.leftpilot594=pilot594[j];tr591.rightpilot594=pilot594[j+1];
    }''')
    s=r(s,'      auto g = cubic_ok ? cir_at(est, j, fr.base, kcen) : cir_interp(a, b, fr.base, t);',r'''
      auto g = cubic_ok ? cir_at(est, j, fr.base, kcen) : cir_interp(a, b, fr.base, t);
      Seg594 q594;
      if(trace594) {
        auto near594=[&](const Cir& c){return std::abs(c.base-fr.base)<=kG/2;};
        q594.cubic=j>=1&&j+2<est.size()&&est[j-1].ok&&est[j+2].ok&&near594(est[j-1])&&near594(a)&&near594(b)&&near594(est[j+2]);
        auto lin=cir_interp(a,b,fr.base,t),cub=cir_at(est,j,fr.base,kcen);
        for(size_t ii=0;ii<g.size();++ii) {
          if(std::abs(g[ii]-(cubic_ok?cub[ii]:lin[ii]))>1e-12)std::abort();
          q594.diff+=std::norm(cub[ii]-lin[ii]);q594.linear+=std::norm(lin[ii]);q594.energy+=std::norm(g[ii]);
        }
      }
''')
    s=r(s,'      if (!dz.ok) continue;\n      double sig2',r'''
      if(trace594){q594.designed=dz.ok;q594.beta=dz.beta;}
      if (!dz.ok) {if(trace594)tr591.segments594.push_back(q594);continue;}
      double sig2''')
    s=r(s,'        for (int mm = 1; mm <= kNb; ++mm) {\n          auto it = hat.find(kk - mm);\n          if (it != hat.end()) z -= dz.b[size_t(mm - 1)] * it->second;\n        }',r'''
        cd original594=z,feedback594(0),fixed594(0);
        for (int mm = 1; mm <= kNb; ++mm) {
          auto it = hat.find(kk - mm);
          if (it != hat.end()) z -= dz.b[size_t(mm - 1)] * it->second;
          if(trace594) {
            auto aa=hatA594.find(kk-mm);
            if((it==hat.end())!=(aa==hatA594.end()))std::abort();
            if(it!=hat.end()) {
              feedback594+=dz.b[size_t(mm-1)]*it->second;
              fixed594+=dz.b[size_t(mm-1)]*aa->second;
              q594.changed+=std::abs(it->second-aa->second)>1e-12;
              ++q594.terms;
            }
          }
        }
        if(trace594) {
          if(std::abs(original594-z-feedback594)>1e-10*std::max(1.,std::abs(original594)+std::abs(z)))std::abort();
          q594.ff+=std::norm(original594);q594.fb+=std::norm(feedback594);q594.delta+=std::norm(feedback594-fixed594);
        }''')
    s=r(s,'        hat[kk] = decide(rate, y, -1);\n        fr.dec[size_t(s)] = hat[kk];  // for the next iteration\'s channel estimates',r'''
        if(trace594||arm594=="fixed")hatA594[kk]=fr.dec[size_t(s)];
        cd decision594=decide(rate,y,-1);
        hat[kk] = arm594=="fixed"?hatA594[kk]:decision594;
        fr.dec[size_t(s)] = decision594;  // for the next iteration's channel estimates''')
    s=r(s,'      }\n    }\n\n    fr.sigma2 = s2sum / kDataLen;',r'''
      }
      if(trace594)tr591.segments594.push_back(q594);
    }

    fr.sigma2 = s2sum / kDataLen;''')
    s=r(s,'  bool dbg, cubic_ok;',r'''
  bool dbg, cubic_ok, first594, trace594=false;
  std::string arm594;
  std::vector<unsigned> known594,pilot594;
  std::map<long,cd> hatA594;
''')
    s=r(s,'dbg && it == 0, cfg.cubic_interp);','dbg && it == 0, cfg.cubic_interp, it == 0);')
    s=r(s,'                if(!d.skip && (d.attempted',r'''
                if(it==0&&std::getenv("SINDRI_CIR594")) {
                  if(!d.skip&&d.segments594.size()!=d.planned)std::abort();
                  std::fprintf(stderr,"C594 %ld %d %zu %d %u %u %u %u %u\n",
                      start,int(replay),f0/size_t(fpb),f,d.skip,d.leftknown594,d.rightknown594,d.leftpilot594,d.rightpilot594);
                  for(size_t seg=0;seg<d.segments594.size();++seg) {
                    const auto& q=d.segments594[seg];
                    std::fprintf(stderr,"S594 %ld %d %zu %d %zu %u %u %u %u %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
                      start,int(replay),f0/size_t(fpb),f,seg,q.cubic,q.designed,q.changed,q.terms,
                      q.diff,q.linear,q.energy,q.beta,q.ff,q.fb,q.delta);
                  }
                }
                if(!d.skip && (d.attempted''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup()
    os.environ.update(SINDRI_Q586='1',SINDRI_SP589='1',SINDRI_DFE591='1',SINDRI_STAGE592='1')
    # Frozen target and disjoint controls: all arms on identical synthetic
    # payload, mode, noise/fading, sample and join boundaries. Long/short twins.
    for seed,snr,fam,ch,edge,null,tag in (
        (5910301,30,'3200','poor','quiet64',False,'target-5910301'),
        (5840301,36,'decoy','poor','quietblock',True,'target-5840301'),
        (5860101,36,'6400','poor','quietblock',False,'target-5860101'),
        (5940001,36,'3200','awgn','boundary',False,'fresh-5940001'),
        (5940101,30,'3200','poor','quiet64',False,'fresh-5940101'),
        (5940201,36,'decoy','poor','quietblock',True,'fresh-5940201')):
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for arm in ('off','cubic','linear','pilot','fixed') if tag.startswith('fresh') else ('cubic','linear','pilot','fixed'):
            os.environ.pop('SINDRI_CIR594',None)
            os.environ.pop('SINDRI_594_ARM',None)
            if arm!='off':os.environ['SINDRI_CIR594']='1'
            if arm in ('linear','pilot','fixed'):os.environ['SINDRI_594_ARM']=arm
            b.run(out,tag+'-'+arm,seed,snr,fam,ch,edge,seed,True,1)

def summarize(out,baseline):
    for f in sorted(out.glob('*-off.jsonl')):
        assert p.rows(f)==p.rows(out/f.name.replace('-off','-cubic')),f
    if baseline:
        for seed,name in ((5910301,'audit-5910301'),(5840301,'audit-5840301'),(5860101,'control-5860101-diagnostic')):
            assert p.rows(out/f'target-{seed}-cubic.jsonl')==p.rows(baseline/(name+'.jsonl'))
    for f in sorted(out.glob('*.jsonl')):
        print(json.dumps(dict(kind='deliveries',file=f.stem,rows=p.rows(f))))
    for arm in ('linear','pilot','fixed'):
        for group in ('target','fresh'):
            paired=defaultdict(int)
            for f in sorted(out.glob(group+'-*-cubic.jsonl')):
                aa=p.rows(f);bb=p.rows(out/f.name.replace('-cubic','-'+arm))
                assert len(aa)==len(bb)==2
                for u,v in zip(aa,bb):
                    assert all(u[k]==v[k] for k in ('test','seed','arm','snr'))
                    paired['n']+=1
                    for q in ('first','second'):
                        x=bool(u[q+'_exact'] and u[q+'_clean']);y=bool(v[q+'_exact'] and v[q+'_clean'])
                        paired[q+'_base']+=x;paired[q+'_arm']+=y
                        paired[q+'_gain']+=y and not x;paired[q+'_loss']+=x and not y
                    for q in ('wrong','extra_clean'):
                        paired[q+'_base']+=u[q];paired[q+'_arm']+=v[q]
                        paired[q+'_new']+=v[q]>u[q];paired[q+'_removed']+=v[q]<u[q]
                    if u['wrong'] and not v['wrong'] and not v['first_clean']:paired['veto']+=1
            print(json.dumps(dict(kind='paired',group=group,arm=arm,**paired)))
    # The inherited actual LLR/reference alignment check; no truth used
    # by the receiver in any of the diagnostic ablations.
    with TemporaryDirectory(dir=out) as tmp:
        path=Path(tmp)
        for f in out.iterdir():
            if f.suffix in ('.trace','.jsonl') and not f.stem.endswith('-off'):
                (path/f.name).symlink_to(f.resolve())
        prev.summarize(path,None)
    # Actual first-stage observations per distinct matched frame/state.
    joined=defaultdict(dict)
    for f in sorted(out.glob('*.trace')):
        if f.stem.endswith('-off'):continue
        case=None;frame_rows={};segs=defaultdict(dict);ll={};held={}
        def close():
            if case is None:return
            starts=[key[0] for key in frame_rows if key[1]==0]
            if not starts:return
            st=starts[0]
            for key,counts in sorted(frame_rows.items()):
                if key[0]!=st:continue
                q=segs[key]
                if q:assert len(q)==8 and set(q)==set(range(8))
                vals=list(q.values())
                def ratio(i,j):
                    den=sum(v[j] for v in vals)
                    return sum(v[i] for v in vals)/den if den else None
                # q columns: cubic, design, changed, terms, diff, linear,
                # native CIR energy, beta, feedforward, feedback, delta.
                row=dict(kind='cir',file=f.stem,case=case,start=key[0],replay=key[1],
                    block=key[2],frame=key[3],skip=counts[0],known=counts[1:3],pilot=counts[3:5],
                    cubic=sum(int(v[0]) for v in vals),design=sum(int(v[1]) for v in vals),
                    changed=sum(int(v[2]) for v in vals),terms=sum(int(v[3]) for v in vals),
                    cir_delta=ratio(4,5),feedback=ratio(9,8),fixed_delta=ratio(10,8),
                    ll0_hash=ll.get((key,0)),hold=held.get(key),segments=len(vals))
                if row['ll0_hash']:
                    tag,arm=f.stem.rsplit('-',1)
                    joined[(tag,tuple(case),*key)][arm]=row['ll0_hash']
                print(json.dumps(row))
        for line in f.read_text().splitlines():
            t=line.split()
            if not t:continue
            if t[0]=='CASE':
                close();case=t[1:];frame_rows={};segs=defaultdict(dict);ll={};held={}
            elif t[0]=='C594':
                key=tuple(map(int,t[1:5]));val=tuple(map(int,t[5:]))
                if key in frame_rows:assert frame_rows[key]==val
                frame_rows[key]=val
            elif t[0]=='S594':
                key=tuple(map(int,t[1:5]));i=int(t[5]);val=tuple(map(float,t[6:]))
                if i in segs[key]:assert segs[key][i]==val
                segs[key][i]=val
            elif t[0]=='LL592':
                key=tuple(map(int,t[1:5]));it=int(t[5])
                if it!=0:continue
                val=hashlib.sha256(' '.join(t[6:]).encode()).hexdigest()
                if (key,it) in ll:assert ll[key,it]==val
                ll[key,it]=val
            elif t[0]=='SP589':
                key=tuple(map(int,t[1:5]))
                val=tuple(map(float,t[12:17]))
                if key in held:assert held[key]==val
                held[key]=val
        close()
    for tag in sorted({k[0] for k in joined}):
        rows=[d for k,d in joined.items() if k[0]==tag]
        mismatches=sum(len(set(d.values()))!=1 for d in rows)
        assert mismatches==0
        print(json.dumps(dict(kind='input_match',tag=tag,union=len(rows),
            all_four=sum(len(d)==4 for d in rows),mismatches=mismatches,
            missing={a:sum(a not in d for d in rows) for a in ('cubic','linear','pilot','fixed')})))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--phase',choices=('run','summarize'),required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--baseline',type=Path)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),o,a.prepared);run(o)
    else:summarize(o,a.baseline)
if __name__=='__main__':main()
