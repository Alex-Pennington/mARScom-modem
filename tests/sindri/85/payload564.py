"""564: held physical data prediction for additional-block A/B hypotheses.

Only known earlier pilots train channel and timing; A/B codewords are scored
on the same data samples. Reference payload/symbols are emitted by the
synthetic scorer AFTER the receiver call and never supplied to the receiver.
The first-lock timing grid is conditional on the native receiver. No
admission, decoder, EOM guard or production change. Also evaluate the frozen
561-first / 562-only-on-unknown physical fallback on fresh controls.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import numpy as np
import subspace562 as sub
import pilot561 as pilot
import physical560 as base
from eom555 import replace_once

CPP=r'''
// 564 diagnostic only. On variant 0 6400S, re-encode A/B as TX map points.
// Known pilots from strictly earlier frames only; no scored data sample
// enters timing, tap fit or qualification. Same raw support for all words.
void syms564(const char* tag,const std::vector<cd>& vals) {
  std::fprintf(stderr,"%s",tag);
  for(auto v:vals)std::fprintf(stderr," %.17g %.17g",v.real(),v.imag());
  std::fprintf(stderr,"\n");
}
std::vector<cd> code564(const Mode& m,const std::vector<uint8_t>& bits) {
  if(bits.empty())return {};
  auto chan=interleave(conv_encode_tb_r34(bits,variant_fec(0)),intlv_increment(m));
  const int bps=bits_per_symbol(m.rate);
  auto scr=scrambler_frame(bps,variant_scram(0));
  std::vector<cd> out;
  for(size_t k=0;k<chan.size();k+=bps) {
    int v=0;for(int j=0;j<bps;++j)v=(v<<1)|chan[k+j];
    out.push_back(cd(map_symbol(m.rate,v,scr[(k/bps)%kDataLen])));
  }
  return out;
}
void bits564(const char* tag,const std::vector<uint8_t>& bits) {
  std::fprintf(stderr,"%s ",tag);
  if(bits.empty())std::fprintf(stderr,"-");
  else for(auto b:bits)std::fprintf(stderr,"%d",int(b));
  std::fprintf(stderr,"\n");
}
void payload564(const std::vector<cf>& r,const std::vector<FrameRec>& frames,
                const Mode& m,int fpb,const std::vector<uint8_t>& a,
                const std::vector<uint8_t>& b,long start,int replay,long ea,long eb) {
  const size_t nb=info_bits_per_block(m);
  std::vector<Shape561> shapes;
  for(size_t f=0;f<std::min(frames.size(),size_t(2*fpb));++f)
    shapes.push_back(frames[f].probe.size()==31?fit561(r,frames[f]):Shape561{});
  for(size_t block=0;block<2;++block) {
    if(frames.size()<(block+1)*size_t(fpb))continue;
    auto word=[&](const std::vector<uint8_t>& x) {
      return x.size()>=(block+1)*nb?std::vector<uint8_t>(x.begin()+block*nb,x.begin()+(block+1)*nb):std::vector<uint8_t>{};
    };
    auto wa=word(a),wb=word(b);
    if(wa.empty()&&wb.empty())continue;
    auto sa=code564(m,wa),sb=code564(m,wb);
    std::fprintf(stderr,"PD564 %ld %d %zu %ld %ld\n",start,replay,block+1,ea,eb);
    bits564("AB564",wa);bits564("BB564",wb);
    for(size_t f=block*size_t(fpb);f<(block+1)*size_t(fpb);++f) {
      if(f==0||shapes[f-1].g.size()!=13)continue;
      const auto& fr=frames[f];
      const auto& prior=shapes[f-1];
      // Causal pilot-to-data forecast, no interpolation from a later probe.
      // Calibrate the same pilot transfer on the most recent *earlier* pilot;
      // split templates are selected on its first half, evaluated on its last.
      Split561 chk;
      if(f>=3)chk=split561(r,frames[f-1].pk,frames[f-1].probe,{shapes[f-3],shapes[f-2]});
      const long lo=2*fr.k0+prior.base+6,hi=2*(fr.k0+kDataLen-1)+prior.base-6;
      // Reject shifted/missing raw support; never fill with synthetic truth.
      if(lo<0||hi>=long(r.size())||hi-lo+1!=499)continue;
      std::fprintf(stderr,"FR564 %zu %d %d %.17g %.17g %.17g\n",f,prior.base,
                   prior.base-frames[f-1].pbase,prior.fit,chk.train,chk.held);
      syms564("G564",prior.g);
      std::vector<cd> obs;for(long n=lo;n<=hi;++n)obs.emplace_back(r[size_t(n)]);
      syms564("Y564",obs);
      const size_t j=(f%size_t(fpb))*kDataLen;
      syms564("A564",sa.empty()?std::vector<cd>{}:std::vector<cd>(sa.begin()+j,sa.begin()+j+kDataLen));
      syms564("B564",sb.empty()?std::vector<cd>{}:std::vector<cd>(sb.begin()+j,sb.begin()+j+kDataLen));
    }
    std::fprintf(stderr,"END564\n");
  }
}
'''

REF=r'''
    // Scorer-only reference after all diagnostic receiver calls. No truth
    // supplied to any RX config, model or candidate-selection operation.
    if(std::getenv("SINDRI_PH560")) {
      TxConfig tx564;tx564.mode={Rate::R6400,Intlv::S};
      auto refbits=bytes_to_bits(first,tx564.msb_first);
      for(int i=31;i>=0;--i)refbits.push_back(uint8_t((kEom>>i)&1));
      size_t nb=info_bits_per_block(tx564.mode);
      refbits.resize(((refbits.size()+nb-1)/nb)*nb,0);
      std::fprintf(stderr,"REF564 ");
      for(auto b:refbits)std::fprintf(stderr,"%d",int(b));
      std::fprintf(stderr,"\n");
      auto symbols=tx_symbols(tx564,first);
      const size_t nf=refbits.size()/nb*intlv_frames(tx564.mode.intlv);
      for(size_t f=0;f<std::min(nf,size_t(18));++f) {
        size_t off=kSyncLen+kModeBlockLen+f*kFrameLen;
        std::fprintf(stderr,"T564 %zu",f);
        for(size_t j=0;j<kDataLen;++j) {
          auto v=symbols[off+j];
          std::fprintf(stderr," %.9g %.9g",v.real(),v.imag());
        }
        std::fprintf(stderr,"\n");
      }
    }
'''

def patch(root,out):
    work=out/'source';src=work/'third_party/m110b-appc/src'
    f=src/'appc_rx.cpp';s=f.read_text()
    s=replace_once(s,'void decode_baseband(std::vector<cf> bb,',CPP+'\nvoid decode_baseband(std::vector<cf> bb,')
    hook='          subspace562(r,frames,m,b,fpb);\n        }'
    s=replace_once(s,hook,hook+'\n        payload564(r,frames,m,fpb,all_bits,bitsB,bu.start_sample,\n                   int(cfg.research_skip_start==bu.start_sample),eom_at,eomB);')
    f.write_text(s)
    f=work/'paired.cpp';s=f.read_text()
    s=replace_once(s,'    const double cpu_ms = 1000.0 * (std::clock() - cpu_start) / CLOCKS_PER_SEC;',
        '    const double cpu_ms = 1000.0 * (std::clock() - cpu_start) / CLOCKS_PER_SEC;\n'+REF)
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

def cx(z):
    a=np.array(z,dtype=float)
    assert len(a)%2==0
    return a[::2]+1j*a[1::2]

def predict(symbols,g):
    assert len(symbols)==256 and len(g)==13
    x=np.zeros(511,complex);x[::2]=symbols
    return np.convolve(x,g,mode='same')[6:505]

def outcome(p561,p562):
    # Frozen conservative fallback. Never override an existing sync,
    # conflict or continuation with rank 2; only resolve a true unknown.
    first=p561['decision']
    return p562['decision'] if first=='unknown' else first

def summarize_data(ob,ref,tx):
    start,replay,blk,ea,eb=ob['key']
    nb=6912;fpb=9
    rt=ref[(blk-1)*nb:blk*nb]
    true=bool(len(rt)==nb)
    bits=ob['bits']; err=[None if not true or b=='-' else sum(x!=y for x,y in zip(b,rt)) for b in bits]
    assert all(b=='-' or len(b)==nb for b in bits)
    rows=[]
    for f,fr in sorted(ob['frames'].items()):
        fit,tr,he=fr['fit']
        y=fr['y'];g=fr['g']
        assert len(y)==499 and len(g)==13
        # Split by temporal horizon from the known previous pilot.
        cuts=[slice(0,249),slice(249,499)]
        energy=[float(np.vdot(y[s],y[s]).real) for s in cuts]
        assert min(energy)>0
        symbols=[fr['a'],fr['b'],tx.get(f,np.array([],complex))]
        if not true:symbols[-1]=np.array([],complex)
        # Full truth known only to scorer. Re-encode map equivalence check on
        # exact block: every expected candidate symbol equals TX.
        for i in range(2):
            if err[i]==0:
                np.testing.assert_allclose(symbols[i],symbols[2],atol=1e-7,rtol=0)
        errors=[]
        for v in symbols:
            if len(v)==0:errors.append(None);continue
            z=y-predict(v,g)
            errors.append([float(np.vdot(z[s],z[s]).real) for s in cuts])
        qualified=bool(fit>=.4 and tr>=.4 and he>=.4)
        rows.append(dict(frame=f,qualified=qualified,energy=energy,sse=errors,
                         train_fit=fit,train=tr,held=he))
    def s(scoped):
        n=len(scoped)
        en=np.sum([x['energy'] for x in scoped],axis=0) if n else np.zeros(2)
        result=[]
        for i in range(3):
            if n==0 or any(x['sse'][i] is None for x in scoped): result.append(None)
            else:result.append((1-np.sum([x['sse'][i] for x in scoped],axis=0)/en).tolist())
        return dict(n=n,reduction=result)
    all_=s(rows); qual=s([x for x in rows if x['qualified']])
    # Diagnostic screen frozen before held results; lack of coverage is
    # unknown. Passing is physical codeword support only, not delivery.
    support=[bool(qual['n']>=6 and v is not None and min(v)>=.4) for v in qual['reduction']]
    return dict(start=start,replay=replay,block=blk,markers=[ea,eb],true_block=true,
                bit_errors=err,ab_bit_diff=None if '-' in bits else sum(a!=b for a,b in zip(*bits)),
                all=all_,qualified=qual,support=support,
                frames=[dict(f=x['frame'],q=x['qualified'],sse=x['sse'],energy=x['energy']) for x in rows])

def summarize(out, data_scorer=summarize_data):
    for path in sorted(out.glob('*.trace')):
        def finish(case,truth,ref,tx,selected,observations,physical):
            if case is None:return
            assert truth is not None and ref is not None
            seen={}
            for ob in observations:
                k=ob['key'][:3]
                if k[0]!=selected:continue
                if k in seen:
                    old=seen[k]
                    assert old['key']==ob['key'] and old['bits']==ob['bits']
                    assert old['frames'].keys()==ob['frames'].keys()
                    for f,fr in ob['frames'].items():
                        assert old['frames'][f]['fit']==fr['fit'] and old['frames'][f]['base']==fr['base']
                        for name in ('g','y','a','b'):
                            np.testing.assert_array_equal(old['frames'][f][name],fr[name])
                    continue # deduplicate only identical native observations
                seen[k]=ob
                print(json.dumps(dict(kind='data',tag=path.stem,case=case,truth=truth,
                    **data_scorer(ob,ref,tx))),flush=True)
            for k,v in physical.items():
                if k[0]==selected:
                    print(json.dumps(dict(kind='physical',tag=path.stem,case=case,truth=truth,
                        start=k[0],replay=k[1],block=k[2],single=v[0]['decision'],
                        rank2=v[1]['decision'],fallback=outcome(*v))),flush=True)

        case=truth=ref=None;tx={};selected=None;observations=[];physical={};ob=fr=None;ex=phy=p561=None
        for line in path.read_text().splitlines():
            a=line.split()
            if not a:continue
            tag=a[0]
            if tag=='CASE':
                finish(case,truth,ref,tx,selected,observations,physical)
                case=a[1:];truth=ref=None;tx={};selected=None;observations=[];physical={};ob=fr=None
            elif tag=='TR560':truth=list(map(int,a[1:]))
            elif tag=='EX560':
                ex=list(map(int,a[1:]))
                if selected is None and ex[1]==0 and ex[0]<truth[1]-480:selected=ex[0]
            elif tag=='PH560':phy=base.classify(line)
            elif tag=='PI561':p561=pilot.classify(line,phy)
            elif tag=='PS562':
                p562=sub.classify(line,phy)
                key=(ex[0],ex[1],p562['block']);v=(p561,p562)
                if key in physical:assert physical[key]==v
                physical[key]=v
            elif tag=='PD564':
                ob=dict(key=tuple(map(int,a[1:])),bits=[],frames={})
            elif tag in ('AB564','BB564'):ob['bits'].append(a[1])
            elif tag=='FR564':
                f=int(a[1]);fr=dict(base=int(a[2]),fit=list(map(float,a[4:])))
                assert f not in ob['frames'];ob['frames'][f]=fr
            elif tag in ('G564','Y564','A564','B564'):
                fr[tag[0].lower()]=cx(a[1:])
            elif tag=='END564':
                observations.append(ob);ob=None
            elif tag=='REF564':ref=a[1]
            elif tag=='T564':tx[int(a[1])]=cx(a[2:])
        finish(case,truth,ref,tx,selected,observations,physical)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--phase',required=True,choices=['residual','fresh','summarize'])
    a=p.parse_args();root=a.root.resolve();out=a.out.resolve()
    if a.phase=='summarize':summarize(out);return
    if not out.exists():
        out.mkdir(parents=True);pilot.build(root,out);sub.patch(root,out);patch(root,out)
    os.environ.pop('SINDRI_NULL_NEXT',None)
    if a.phase=='residual':
        # New raw data instrumentation on six targeted former residuals;
        # ordinary twins retained as controls, not counted as repeat evidence.
        for tag,s,t,edge,twin in base.RESIDUALS:
            base.run(out,tag,s,36,'3200','poor',edge,t,twin,2)
    else:
        # 16 fresh disjoint synthetic waveforms: four pairs per channel.
        # True short vs same first-codeword longer, same/mixed rate,
        # modulated decoy, and pure noise tail.
        families=(('3200','quietblock'),('6400','boundary'),('decoy','boundary'),('decoy','quietblock'))
        for i,ch in enumerate(('awgn','poor')):
            for j,(family,edge) in enumerate(families):
                if j==3:os.environ['SINDRI_NULL_NEXT']='1'
                else:os.environ.pop('SINDRI_NULL_NEXT',None)
                seed=5640001+1000*i+100*j
                base.run(out,f'fresh-{ch}-{j}',seed,36,family,ch,edge,seed,True,1)

if __name__=='__main__':main()
