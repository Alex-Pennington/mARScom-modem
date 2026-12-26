"""586 native clean-gate attribution: offline read-only diagnostics.

Instrument all native quality predicates and both pre-selection block reports.
Never change a receiver threshold, decision, replay policy or admission.
Synthetic truth remains solely in the inherited harness.
"""
import argparse,json,os,subprocess
from pathlib import Path
import extent584 as prev
import physical560 as b
from eom555 import replace_once

HELPER=r'''
unsigned q586(const BlockReport& b, Mode m,const RxConfig& c,int fpb) {
  // Same native quality predicates, independently enumerated instead of
  // short-circuited. Bit masks only describe the original gate.
  unsigned fail=0;
  if(m.rate==Rate::R12800) {
    if(!(b.snr_db>=c.clean_min_snr_db_uncoded))fail|=2;
    if(b.erased!=0)fail|=4;
  } else {
    const int ri=int(m.rate)-1;
    if(!(b.raw_ber>=0&&b.raw_ber<=c.clean_max_raw_ber))fail|=1;
    if(!(b.snr_db>=c.clean_min_snr_db[ri]))fail|=2;
    if(!(b.erased<=c.clean_max_erased_frac*double(fpb*kDataLen)))fail|=4;
    if(!(b.soft_ber>=0&&b.soft_ber<=c.clean_max_soft_ber[ri]))fail|=8;
  }
  return fail;
}
void traceq586(const char* arm,const std::vector<BlockReport>& v,Mode m,
               const RxConfig& c,int fpb,long stamp,bool replay) {
  for(size_t j=0;j<v.size();++j) {
    const auto& b=v[j];
    double snr=m.rate==Rate::R12800?c.clean_min_snr_db_uncoded:c.clean_min_snr_db[int(m.rate)-1];
    double soft=m.rate==Rate::R12800?-1:c.clean_max_soft_ber[int(m.rate)-1];
    double erase=m.rate==Rate::R12800?0:c.clean_max_erased_frac*double(fpb*kDataLen);
    std::fprintf(stderr,
      "Q586B %ld %d %s %zu %d %.17g %.17g %.17g %d %ld %ld %.17g %.17g %.17g %.17g %u\n",
      stamp,int(replay),arm,j,b.index,b.raw_ber,b.soft_ber,b.snr_db,b.erased,
      b.reencode_errors,b.reencode_compared,c.clean_max_raw_ber,soft,snr,erase,q586(b,m,c,fpb));
  }
}
'''

def build(root,out):
    prev.build(root,out)
    src=out/'source/third_party/m110b-appc/src'
    f=src/'appc_rx.cpp'
    s=replace_once(f.read_text(),'void decode_baseband(std::vector<cf> bb,',HELPER+'\nvoid decode_baseband(std::vector<cf> bb,')
    s=replace_once(s,'      if (takeB) {',r'''      if(!read&&std::getenv("SINDRI_Q586")) {
        bool replay=cfg.research_skip_start==bu.start_sample;
        std::fprintf(stderr,"Q586P %ld %d %s %d %ld %ld %zu %zu\n",
             bu.start_sample,int(replay),mode_name(m).c_str(),int(takeB),eom_at,eomB,
             bu.blocks.size(),blocksB.size());
        traceq586("A",bu.blocks,m,cfg,fpb,bu.start_sample,replay);
        traceq586("B",blocksB,m,cfg,fpb,bu.start_sample,replay);
      }
      if (takeB) {''')
    s=replace_once(s,'    bu.clean = ok;',r'''    if(!read&&std::getenv("SINDRI_Q586")) {
      unsigned fail=(bu.eom_seen?0:16)|(bu.blocks.empty()?32:0);
      for(const auto& b:bu.blocks)fail|=q586(b,m,cfg,fpb);
      if (bu.probes>0 && bu.probe_sign_errors*100>cfg.max_probe_sign_errors_frac_pct*bu.probes)fail|=64;
      if(ok!=(fail==0))std::abort();
      bool replay=cfg.research_skip_start==bu.start_sample;
      std::fprintf(stderr,"Q586G %ld %d %s %d %zu %zu %d %d %d %d %d %u\n",
          bu.start_sample,int(replay),mode_name(m).c_str(),int(bu.second_pass),bu.bits.size(),
          bu.blocks.size(),int(bu.eom_seen),int(ok),bu.probes,bu.probe_sign_errors,
          cfg.max_probe_sign_errors_frac_pct,fail);
      traceq586("S",bu.blocks,m,cfg,fpb,bu.start_sample,replay);
    }
    bu.clean = ok;''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def setup():
    os.environ['SINDRI_H582']='1'
    os.environ['SINDRI_EXT584']='1'
    os.environ['SINDRI_EXT584_AUDIT']='1'
    os.environ.pop('SINDRI_H582_STEP',None)
    os.environ.pop('SINDRI_NULL_NEXT',None)

def run_audit(out):
    setup();os.environ['SINDRI_Q586']='1'
    b.run(out,'audit-5821101',5821101,36,'3200','poor','boundary',5821101,True,1)
    os.environ['SINDRI_NULL_NEXT']='1'
    b.run(out,'audit-5840301',5840301,36,'decoy','poor','quietblock',5840301,True,1)

def run_controls(out):
    # Frozen before fresh runs. Separate 6 generator seeds, each true-short /
    # longer-prefix twin, including a null successor. No threshold sweep.
    setup()
    for i,(snr,ch,fam,edge,null) in enumerate((
        (36,'awgn','3200','boundary',False),
        (36,'poor','6400','quietblock',False),
        (36,'poor','decoy','boundary',False),
        (36,'poor','decoy','quietblock',True),
        (30,'poor','3200','boundary',False),
        (30,'awgn','6400','quiet64',False))):
        seed=5860001+i*100
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for arm in ('stock','diagnostic'):
            os.environ.pop('SINDRI_Q586',None)
            if arm=='diagnostic':os.environ['SINDRI_Q586']='1'
            b.run(out,f'control-{seed}-{arm}',seed,snr,fam,ch,edge,seed,True,1)

def parse(path):
    case=None;out=[]
    for l in path.read_text().splitlines():
        z=l.split()
        if not z:continue
        if z[0]=='CASE':
            case=z[1:]
        elif z[0]=='Q586P':
            s,replay,mode,choose,ea,eb,na,nb=z[1:]
            out.append(dict(case=case,kind='pass',start=int(s),replay=int(replay),mode=mode,choose=int(choose),
                            eomA=int(ea),eomB=int(eb),blocksA=int(na),blocksB=int(nb)))
        elif z[0]=='Q586G':
            s,replay,mode,selected,bits,blocks,eom,clean,probes,signs,limit,mask=z[1:]
            out.append(dict(case=case,kind='gate',start=int(s),replay=int(replay),mode=mode,B=int(selected),
                            bits=int(bits),blocks=int(blocks),eom=int(eom),clean=int(clean),probes=int(probes),
                            signs=int(signs),sign_limit=int(limit),mask=int(mask)))
        elif z[0]=='Q586B':
            s,replay,arm,j,idx,raw,soft,snr,erase,err,n,rawlimit,softlimit,snrlimit,eraselimit,mask=z[1:]
            out.append(dict(case=case,kind='block',start=int(s),replay=int(replay),arm=arm,j=int(j),index=int(idx),
                raw=float(raw),soft=float(soft),snr=float(snr),erase=int(erase),err=int(err),n=int(n),
                rawlimit=float(rawlimit),softlimit=float(softlimit),snrlimit=float(snrlimit),eraselimit=float(eraselimit),mask=int(mask)))
    return out

def rows(path):
    return [{k:v for k,v in json.loads(l).items() if k!='decode_cpu_ms'} for l in path.read_text().splitlines()]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--phase',choices=('audit','controls','summarize'),required=True)
    ap.add_argument('--baseline',type=Path)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='audit':build(a.root.resolve(),out);run_audit(out);return
    if a.phase=='controls':
        if not (out/'paired').is_file():build(a.root.resolve(),out)
        run_controls(out);return
    for f in sorted(out.glob('control-*-stock.jsonl')):
        d=out/f.name.replace('-stock','-diagnostic')
        assert len(rows(f))==len(rows(d))==2
        assert rows(f)==rows(d),f
    for f in sorted(out.glob('*.trace')):
        for row in parse(f):print(json.dumps(dict(file=f.stem,**row),sort_keys=True))
        if a.baseline and f.stem.startswith('audit-'):
            assert rows(out/(f.stem+'.jsonl'))==rows(a.baseline/(f.stem+'.jsonl')),f
if __name__=='__main__':main()
