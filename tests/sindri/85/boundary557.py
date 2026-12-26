"""Appendix C offline EOM diagnostic: short suffix and B-only continuation veto.

Use the public 555/556 kit. Build copied sources only. The B-only path never
publishes the alternative payload. A's re-encoded support is correlated with B,
not independent proof of payload truth. Require a clean B alternative, zero
fill, same-start exact prefix, one-block cap, no apparent interior acquisition,
and independent-of-payload raw detector screen. No production/stream change.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
from eom555 import replace_once
from lookahead556 import compile_probe

def build(root, out):
    # Construct the exact 556 experiment; then instrument its copied source.
    compile_probe(root, out)
    work = out/'source'
    src = work/'third_party/m110b-appc/src'
    f = src/'appc_rx.h'
    s = f.read_text()
    s = replace_once(s, 'bool research_dense = false, research_agree = false;',
        '''bool research_dense = false, research_agree = false;
  bool research_short = false, research_b_only = false, research_zero = false;
  double research_cross_raw = 1, research_cross_soft = 1, research_inner_sync = 1;
  size_t research_cross_bits = 0;''')
    f.write_text(s)
    f = src/'appc_rx.cpp'
    s = f.read_text()
    # Same LLR construction as the first pass, no extra Viterbi. Score the
    # full B word on A symbols using the existing code and interleaver.
    start = s.index('  const int bps = bits_per_symbol(m.rate);', s.index('BlockDecode decode_block_raw('))
    stop = s.index('  BlockDecode out;', start)
    llr = s[start:stop]
    helper = '''// Cross-pass score; no use of truth or expected endpoint.
std::pair<double,double> cross557(const Mode& m, const std::vector<FrameRec>& frames,
                                  size_t f0, int variant, const std::vector<uint8_t>& bits) {
''' + llr + '''  auto dl = deinterleave(llr, intlv_increment(m));
  auto re = conv_encode_tb_r34(bits, variant_fec(variant));
  double bad=0, sum=0; size_t errors=0, used=0;
  for(size_t i=0;i<re.size();++i) {
    if(dl[i]==0 || !std::isfinite(dl[i])) continue;
    const double mass=std::abs(dl[i]);
    sum+=mass; ++used;
    if((dl[i]<0)!=(re[i]!=0)) { bad+=mass; ++errors; }
  }
  if(used<0.95*re.size() || !(sum>0)) return {1,1};
  return {double(errors)/used,bad/sum};
}

'''
    s = replace_once(s, '// Decode one interleaver block. A frame', helper+'// Decode one interleaver block. A frame')
    hook = '''      // 557: inspect both complete hard streams before either is discarded.
      if (!read && cfg.variant==0 && m.rate==Rate::R6400 && m.intlv==Intlv::S) {
        auto tail = [](const std::vector<uint8_t>& bits,long at) {
          if(at<0 || size_t(at)+32>bits.size()) return std::pair<size_t,size_t>{0,0};
          auto i=bits.begin()+at+32;
          const size_t n=std::min(size_t(64),size_t(bits.end()-i));
          return std::pair<size_t,size_t>{n,size_t(std::count(i,i+n,uint8_t(1)))};
        };
        const auto ta=tail(all_bits,eom_at),tb=tail(bitsB,eomB);
        auto short_dense=[](const auto& t){return t.first>=16 && t.first<64 && 4*t.second>=t.first;};
        bu.research_short = eom_at>=0 && eom_at==eomB &&
            short_dense(ta) && short_dense(tb) &&
            std::equal(all_bits.begin(),all_bits.begin()+eom_at,bitsB.begin());
        bu.research_b_only = takeB && eomB>=0 && eom_at!=eomB;
        bu.research_zero = eomB>=0 && bitsB.size()>=size_t(eomB)+32 &&
          std::all_of(bitsB.begin()+eomB+32,bitsB.end(),[](uint8_t x){return x==0;});
        size_t shared=std::min(all_bits.size(),bitsB.size()),diff=0;
        for(size_t i=0;i<shared;++i)diff+=all_bits[i]!=bitsB[i];
        if(cfg.research_skip_start==bu.start_sample && cfg.research_block_limit>1 &&
           blocksB.size()==cfg.research_block_limit &&
           frames.size()>=blocksB.size()*size_t(fpb) && eomB>=0) {
          const size_t bi=blocksB.size()-1,nb=info_bits_per_block(m);
          const auto begin=bitsB.begin()+bi*nb;
          const std::vector<uint8_t> word(begin,begin+nb);
          const auto cross=cross557(m,frames,bi*fpb,0,word);
          bu.research_cross_raw=cross.first; bu.research_cross_soft=cross.second;
          bu.research_cross_bits=nb;
          // A newly acquired sync may share the same probe grid. Use all
          // precomputed detector candidates, incl. those hidden by busy.
          // Exclude the original start; screen the additional block.
          const long lower=start2+frames[bi*fpb].k0*kSps-40*kSps;
          const long upper=start2+(frames.back().pk+long(frames.back().probe.size()))*kSps;
          bu.research_inner_sync=0;
          for(const auto& d:dets)if(d.n>=lower && d.n<upper)
            bu.research_inner_sync=std::max(bu.research_inner_sync,d.metric);
        }
        if(std::getenv("SINDRI_EOM_TRACE"))
          std::fprintf(stderr,"AB557 %ld %d %zu %zu %ld %ld %zu %zu %zu %zu %zu %zu %zu %.7f %.7f %.5f %d %d %d %d\\n",
            bu.start_sample,int(cfg.research_skip_start==bu.start_sample),all_bits.size(),bitsB.size(),
            eom_at,eomB,ta.first,ta.second,tb.first,tb.second,shared,diff,
            bu.research_cross_bits,bu.research_cross_raw,bu.research_cross_soft,bu.research_inner_sync,
            int(takeB),int(bu.research_short),int(bu.research_zero),int(bu.research_b_only));
      }
'''
    s=replace_once(s,'      if (takeB) {',hook+'      if (takeB) {')
    f.write_text(s)
    f=work/'paired.cpp'
    s=f.read_text()
    # Veto only; retain the earlier 556 consensus repair and dense veto.
    s=replace_once(s,'        if (!b.research_dense && j+1<bursts.size() &&',
        '''        if (std::getenv("SINDRI_557") && b.research_short) {
          b.clean=false;
          std::fprintf(stderr,"SHORT557 %zu\\n",b.bits.size());
        }
        if (!b.research_dense && !(std::getenv("SINDRI_557") && b.research_short) && j+1<bursts.size() &&''')
    s=replace_once(s,'        int n=0; const Burst* unique=nullptr;',
        '        int n=0, veto=0; const Burst* unique=nullptr;')
    s=replace_once(s,'!a.clean || !a.eom_seen || !a.research_agree || a.research_dense ||',
        '!a.clean || !a.eom_seen || a.research_dense ||')
    s=replace_once(s,'          ++n; unique=&a;',
        '''          if(a.research_agree) {++n; unique=&a;}
          else if(std::getenv("SINDRI_557") && a.research_b_only && a.research_zero &&
            a.research_cross_bits && a.research_cross_raw<=cfg.clean_max_raw_ber &&
            a.research_cross_soft<=0.01 && a.research_inner_sync<cfg.detect_floor) ++veto;''')
    s=replace_once(s,'          b=*unique;\n        }',
        '''          b=*unique;
        } else if (veto==1 && n==0) {
          b.clean=false;
          std::fprintf(stderr,"BCROSS557 %zu\\n",b.bits.size());
        }''')
    # Exact one-block prefix twins: shorter first payload ends at the marker
    # while the longer contains that marker plus zeros to the block end.
    # Paired acquisition remains unchanged; only scorer sees this selection.
    s=replace_once(s,'      for (const std::string label : {"ordinary", "earlier_block"}) {',
        '''      if(std::getenv("SINDRI_TARGET") &&
          channel.seed!=std::strtoul(std::getenv("SINDRI_TARGET"),nullptr,10)) continue;
      const bool twin=std::getenv("SINDRI_TWIN")!=nullptr;
      const size_t twin_pos=twin ? (edge=="boundary" ? block-6 : 8+rng()%(block/4)) : 0;
      for (const std::string label : {"ordinary", "earlier_block"}) {''')
    s=replace_once(s,'          const auto marker=edge=="boundary" ? block-6 : random_offset;',
        '          const auto marker=twin ? twin_pos : edge=="boundary" ? block-6 : random_offset;')
    s=replace_once(s,'          if (edge=="quietblock") std::fill(payload.begin()+marker+4,payload.begin()+block,0);',
        '''          if (edge=="quietblock" || twin) std::fill(payload.begin()+marker+4,payload.begin()+block,0);
        } else if(twin) {
          payload.resize(twin_pos);''')
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

def run(out, tag, seed, snr, family, channel, edge, target=None, twin=False, trials=2):
    for arm in ('baseline','prior','candidate') if twin or tag.startswith('fresh-') else ('baseline','candidate'):
        env=dict(os.environ,SINDRI_EOM_TRACE='1',SINDRI_TRIALS=str(trials),
                 SINDRI_EDGE=edge,SINDRI_CHANNEL=channel)
        for v in ('SINDRI_DENSE','SINDRI_REPAIR','SINDRI_CONTINUATION','SINDRI_557','SINDRI_TARGET','SINDRI_TWIN'):
            env.pop(v,None)
        if arm!='baseline':env['SINDRI_CONTINUATION']='1'
        if arm=='candidate':env['SINDRI_557']='1'
        if target is not None:env['SINDRI_TARGET']=str(target)
        if twin:env['SINDRI_TWIN']='1'
        with (out/f'{tag}-{arm}.jsonl').open('w') as f,(out/f'{tag}-{arm}.trace').open('w') as t:
            subprocess.run([out/'paired',str(snr),str(seed),family],env=env,stdout=f,stderr=t,check=True)
    a,b=[{(r['seed'],r['test'],r['arm']):r for r in map(json.loads,(out/f'{tag}-{x}.jsonl').read_text().splitlines())} for x in ('baseline','candidate')]
    assert a.keys()==b.keys() and len(a)==(6 if target else 6*trials)
    for policy in (-1,0,1):
        keys=[k for k in a if k[-1]==policy]
        ans={'tag':tag,'policy':policy,'cases':len(keys)}
        for p in ('first','second'):
            def accept(row):return row[p+'_exact'] and row[p+'_clean']
            def wrong(row):return row[p+'_clean'] and not row[p+'_exact']
            ans[p]={'exact':[sum(accept(d[k]) for k in keys) for d in (a,b)],
                    'wrong':[sum(wrong(d[k]) for k in keys) for d in (a,b)],
                    'lost':[k[:2] for k in keys if accept(a[k]) and not accept(b[k])],
                    'raw_lost':[k[:2] for k in keys if a[k][p+'_exact'] and not b[k][p+'_exact']],
                    'new_wrong':[k[:2] for k in keys if wrong(b[k]) and not wrong(a[k])],
                    'gained':[k[:2] for k in keys if accept(b[k]) and not accept(a[k])]}
        ans['report_changes']=[k[:2] for k in keys if a[k]['burst_count']!=b[k]['burst_count']]
        ans['extra_clean']=[sum(d[k]['extra_clean'] for k in keys) for d in (a,b)]
        # following fields as strong pair identity guards, not just counts
        ans['second_changes']=[k[:2] for k in keys if any(a[k][f]!=b[k][f] for f in ('second_exact','second_clean','second_start','second_join_error'))]
        print(json.dumps(ans),flush=True)

def summarize_fresh(out):
    """Reconcile identities over all 48 fresh waveforms, not summed policies."""
    rows={}
    for path in sorted(out.glob('fresh-*.jsonl')):
        tag,arm=path.stem.rsplit('-',1)
        for r in map(json.loads,path.read_text().splitlines()):
            k=(tag,r['seed'],r['test'],r['arm'])
            table=rows.setdefault(arm,{})
            assert k not in table
            table[k]=r
    assert set(rows)=={'baseline','prior','candidate'}
    assert len(rows['baseline'])==144
    assert rows['baseline'].keys()==rows['prior'].keys()==rows['candidate'].keys()
    for policy in (-1,0,1):
        keys=[k for k in rows['baseline'] if k[-1]==policy]
        assert len(keys)==48
        for arm in ('baseline','prior'):
            a,b=rows[arm],rows['candidate']
            report={'from':arm,'to':'candidate','policy':policy,'cases':len(keys)}
            report['non_cpu_changed']=[k[:3] for k in keys if any(
                a[k][f]!=b[k][f] for f in a[k] if f!='decode_cpu_ms')]
            for field in ('first','second'):
                def exact(r):return bool(r[field+'_exact'] and r[field+'_clean'])
                def wrong(r):return bool(r[field+'_clean'] and not r[field+'_exact'])
                report[field]={'clean_exact':[sum(exact(d[k]) for k in keys) for d in (a,b)],
                    'raw_exact':[sum(d[k][field+'_exact'] for k in keys) for d in (a,b)],
                    'wrong':[sum(wrong(d[k]) for k in keys) for d in (a,b)],
                    'gains':[k[:3] for k in keys if exact(b[k]) and not exact(a[k])],
                    'losses':[k[:3] for k in keys if exact(a[k]) and not exact(b[k])],
                    'new_wrong':[k[:3] for k in keys if wrong(b[k]) and not wrong(a[k])],
                    'wrong_removed':[k[:3] for k in keys if wrong(a[k]) and not wrong(b[k])],
                    'raw_loss':[k[:3] for k in keys if a[k][field+'_exact'] and not b[k][field+'_exact']]}
            report['extra_clean']=[sum(d[k]['extra_clean'] for k in keys) for d in (a,b)]
            print(json.dumps(report),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--phase',choices=['diagnosis','fresh','summarize'],default='diagnosis')
    args=p.parse_args()
    out=args.out.resolve()
    if args.phase=='summarize':
        summarize_fresh(out)
        return
    out.mkdir(parents=True,exist_ok=False)
    build(args.root.resolve(),out)
    if args.phase=='diagnosis':
        for tag,seed,target,edge in [('residual1',5561001,5561001,'quiet64'),('residual2',5561101,5561102,'quietblock'),('residual3',5561201,5561202,'boundary')]:
            run(out,tag,seed,36,'3200','poor',edge,target=target)
    else:
        # Frozen disjoint controls: same-rate and mixed-rate joins, true
        # terminal prefix twins, boundary and shortfill, two channels.
        for i,(channel,snr) in enumerate([('awgn',36),('poor',36)]):
            for j,(family,edge,twin) in enumerate([('3200','quiet64',False),('3200','boundary',False),('3200','quietblock',True),('6400','quietblock',True),('decoy','boundary',True),('3200','shortfill',False)]):
                run(out,f'fresh-{channel}-{j}',5570001+1000*i+100*j,snr,family,channel,edge,twin=twin)
        summarize_fresh(out)
if __name__=='__main__':main()
