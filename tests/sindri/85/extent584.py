"""584: selected B extent versus processed A busy end, offline diagnostic.

Run the existing bounded same-start replay on otherwise-skipped B-only marker
disagreements, but NEVER promote/veto its result under the new diagnostic
branch. The native receiver and all preexisting admission rules are unchanged.
Truth comparisons only in harness reporting. Pair original and diagnostic on
fresh twins; one newly-discovered residual is specifically targeted.
"""
import argparse,json,os,subprocess
from pathlib import Path
import header582 as p
import physical560 as b
from eom555 import replace_once

def build(root,out):
    p.build(root,out)
    src=out/'source/third_party/m110b-appc/src';f=out/'source/paired.cpp'
    s=replace_once(f.read_text(),'''        if (!b.research_dense && !(std::getenv("SINDRI_557") && b.research_short) && j+1<bursts.size() &&
            bursts[j+1].start_s < b.end_s+half_block_s) continue;''','''        const bool skip_native=!b.research_dense && !(std::getenv("SINDRI_557") && b.research_short) && j+1<bursts.size() &&
            bursts[j+1].start_s < b.end_s+half_block_s;
        // No selected-end waveform claim from this nominal coordinate alone.
        // Candidate eligibility is mode/selected block count, not payload truth.
        const double selected_end=b.start_s+
            (kSyncLen+kModeBlockLen+double(b.blocks.size())*intlv_frames(b.mode.intlv)*kFrameLen)/2400.;
        const bool extent_gap=skip_native && b.research_b_only && !b.blocks.empty() &&
            bursts[j+1].start_s>=selected_end+half_block_s;
        const bool extra584=extent_gap && std::getenv("SINDRI_EXT584");
        if(skip_native) std::fprintf(stderr,"EXT584S %ld %zu %zu %.9f %.9f %.9f %d %d %d\\n",
            b.start_sample,b.bits.size(),b.blocks.size(),selected_end,b.end_s,bursts[j+1].start_s,
            int(b.research_b_only),int(extent_gap),int(extra584));
        if (skip_native && !extra584) continue;''')
    s=replace_once(s,'''        for (const auto& a:replay) {
          if (a.start_sample!=b.start_sample''','''        for (const auto& a:replay) {
          if(extra584 || std::getenv("SINDRI_EXT584_AUDIT")) {
            bool prefix=a.bits.size()>=b.bits.size()&&std::equal(b.bits.begin(),b.bits.end(),a.bits.begin());
            // Synthetic truth checked solely for diagnostic reporting.
            bool exact=a.eom_seen&&a.bits.size()==first.size()*8&&a.bytes==first;
            auto truth=bytes_to_bits(first,false);
            size_t compared=std::min(a.bits.size(),truth.size()),bad=0;
            for(size_t i=0;i<compared;++i)bad+=a.bits[i]!=truth[i];
            std::fprintf(stderr,"EXT584R %ld %s %d %d %zu %zu %d %d %d %d %d %.6f %.6f %.6f %zu %zu\\n",
                a.start_sample,mode_name(a.mode).c_str(),int(a.clean),int(a.eom_seen),a.bits.size(),a.blocks.size(),
                int(prefix),int(exact),int(a.research_agree),int(a.research_b_only),int(a.research_zero),
                a.research_cross_raw,a.research_cross_soft,a.research_inner_sync,compared,bad);
            unsigned reason=0;
            if(a.start_sample!=b.start_sample || a.mode.rate!=b.mode.rate ||
               a.mode.intlv!=b.mode.intlv || a.variant!=b.variant) reason|=1;
            if(!a.clean || !a.eom_seen || a.research_dense) reason|=2;
            if(a.bits.size()<b.bits.size()+32) reason|=4;
            if(a.blocks.size()<b.blocks.size() || a.blocks.size()>b.blocks.size()+1) reason|=8;
            if(a.end_s<a.start_s || (j+1<bursts.size() && a.end_s>bursts[j+1].start_s)) reason|=16;
            if(!prefix) reason|=32;
            uint32_t embedded=0;
            if(a.bits.size()>=b.bits.size()+32)
              for(size_t k=b.bits.size();k<b.bits.size()+32;++k) embedded=(embedded<<1)|a.bits[k];
            if(embedded!=kEom) reason|=64;
            if(!a.research_agree) reason|=128;
            std::fprintf(stderr,"EXT584A %ld %u %d %d %d %.9f %.9f %d %d %d\\n",
                a.start_sample,reason,int(a.research_dense),int(a.research_agree),int(a.research_b_only),
                a.end_s,(j+1<bursts.size()?bursts[j+1].start_s:-1.),int(a.clean),int(a.eom_seen),int(prefix));
          }
          if (a.start_sample!=b.start_sample''')
    s=replace_once(s,'''        if(n==1) {
          std::fprintf(stderr,"CONTINUATION''','''        if(extra584) {
          std::fprintf(stderr,"EXT584D %ld %d %d\\n",b.start_sample,n,veto);
          continue; // NEVER alter original 557 outcome for extra diagnostic replay.
        }
        if(n==1) {
          std::fprintf(stderr,"CONTINUATION''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')],check=True)

def summarize(out):
    for path in sorted(out.glob('*.trace')):
        case=None;truth=None;skips=[];rep=[];verdict=[]
        def finish():
            if case is not None:
                print(json.dumps(dict(tag=path.stem,case=case,truth=truth,skips=skips,replay=rep,verdict=verdict)),flush=True)
        for l in path.read_text().splitlines():
            z=l.split()
            if not z:continue
            if z[0]=='CASE':
                finish();case=z[1:];truth=None;skips=[];rep=[];verdict=[]
            elif z[0]=='TR560':truth=list(map(int,z[1:]))
            elif z[0]=='EXT584S':
                s,nb,nblocks,se,ae,ns,bo,gap,active=map(float,z[1:])
                skips.append(dict(start=int(s),bits=int(nb),blocks=int(nblocks),selected_end=se,processed_end=ae,next=ns,
                                  b_only=bool(bo),gap=bool(gap),active=bool(active)))
            elif z[0]=='EXT584R':
                s,mode,*r=z[1:]
                cl,eom,nb,nblocks,prefix,exact,agree,bo,zero,raw,soft,inner,cmp,bad=map(float,r)
                rep.append(dict(start=int(s),mode=mode,clean=bool(cl),eom=bool(eom),bits=int(nb),blocks=int(nblocks),
                                prefix=bool(prefix),exact=bool(exact),agree=bool(agree),b_only=bool(bo),zero=bool(zero),
                                raw=raw,soft=soft,inner=inner,compared=int(cmp),bad=int(bad)))
            elif z[0]=='EXT584D':verdict.append(list(map(int,z[1:])))
        finish()
    # Fresh paired receiver row identity invariant (CPU excluded).
    for f in sorted(out.glob('fresh-*-stock.jsonl')):
        q=out/f.name.replace('-stock.jsonl','-diagnostic.jsonl')
        a=[json.loads(l) for l in f.read_text().splitlines()]
        d=[json.loads(l) for l in q.read_text().splitlines()]
        assert len(a)==len(d)==2
        diff=[(x['seed'],x['test'],k) for x,y in zip(a,d) for k in x if k!='decode_cpu_ms' and x[k]!=y[k]]
        assert not diff,diff

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--phase',choices=('run','summarize','audit'),required=True)
    a=ap.parse_args();out=a.out.resolve();root=a.root.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.phase=='summarize':summarize(out);return
    build(root,out);os.environ['SINDRI_H582']='1'
    os.environ.pop('SINDRI_H582_STEP',None);os.environ.pop('SINDRI_NULL_NEXT',None)
    os.environ['SINDRI_EXT584']='1'
    if a.phase=='audit':
        os.environ['SINDRI_EXT584_AUDIT']='1'
        b.run(out,'audit-5821101',5821101,36,'3200','poor','boundary',5821101,True,1)
        os.environ['SINDRI_NULL_NEXT']='1'
        b.run(out,'audit-5840301',5840301,36,'decoy','poor','quietblock',5840301,True,1)
        return
    # Target ONLY newly discovered residual, not the earlier six. Existing
    # twin is paired to unstepped 582 result. No extra publication.
    b.run(out,'target-5821101',5821101,36,'3200','poor','boundary',5821101,True,1)
    # Four fresh controls: mix, same mode, decoy, pure noise. Disjoint seeds.
    for i,(ch,fam,edge) in enumerate((('awgn','3200','boundary'),('poor','6400','quietblock'),
                                      ('poor','decoy','boundary'),('poor','decoy','quietblock'))):
        seed=5840001+i*100
        if i==3:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        for arm in ('stock','diagnostic'):
            os.environ.pop('SINDRI_EXT584',None)
            if arm=='diagnostic':os.environ['SINDRI_EXT584']='1'
            b.run(out,f'fresh-{ch}-{i}-{arm}',seed,36,fam,ch,edge,seed,True,1)

if __name__=='__main__':main()
