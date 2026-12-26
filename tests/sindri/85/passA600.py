"""600: actual first-pass DD RLS/phase provenance, before any pass-B iteration.
Trace-only; truth comparison is offline after RX. No guard or policy changes.
"""
import argparse, hashlib, json, os, shutil, subprocess
from collections import Counter, defaultdict
from pathlib import Path
import feedback598 as prev
import quality586 as p
import physical560 as b
from eom555 import replace_once as r

TARGET=prev.TARGET[0:3]+prev.FRESH[1:3]
FRESH=((6000001,36,'3200','awgn','boundary',False),
       (6000101,30,'6400','poor','quiet64',False),
       (6000201,36,'decoy','poor','quietblock',True))

def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'struct FrameRec {',r'''
struct DD600 {
    cd y,ff,fb,dd;
    double dd2,gate,phase,freq,phase_delta,freq_delta,tap_delta;
    bool reliable;
};
struct FrameRec {
    std::vector<DD600> dd600;
    double previous600=-1,following600=-1;
    int before600=0,after600=0;
''')
    s=r(s,'      const Eq eq_start = eq;',r'''
      bool trace600=!read && m.rate==Rate::R6400 && m.intlv==Intlv::S && std::getenv("SINDRI_A600");
      if(trace600) {
        fr.dd600.reserve(kDataLen);
        fr.previous600=bu.frames?last_perr:-1.;
        fr.before600=eq.off;
      }
      const Eq eq_start = eq;''')
    s=r(s,'        eq.update(u, y, dd, rel);',r'''
        if(trace600) {
          DD600 d{};
          d.y=y;d.dd=dd;d.dd2=std::norm(y-dd);d.gate=dd_gate2;d.reliable=rel;
          for(int i=0;i<eq.n;i++) {
            if(i<eq.nf)d.ff+=std::conj(eq.w[i])*u[i];
            else d.fb+=std::conj(eq.w[i])*u[i];
          }
          d.phase=eq.phase;d.freq=eq.freq;
          auto w=eq.w;
          eq.update(u,y,dd,rel);
          d.phase_delta=eq.phase-d.phase;d.freq_delta=eq.freq-d.freq;
          for(int i=0;i<eq.n;i++)d.tap_delta+=std::norm(eq.w[i]-w[i]);
          fr.dd600.push_back(d);
        } else eq.update(u,y,dd,rel);''')
    s=r(s,'      probe_sig.push_back(perr);',r'''
      if(trace600){fr.following600=last_perr;fr.after600=eq.off;}
      probe_sig.push_back(perr);''')
    s=r(s,'                std::fprintf(stderr,"LL592 %ld %d %zu %d %d %.17g",start,int(replay),f0/size_t(fpb),f,it,o.sigma);',r'''
                if(it==0 && std::getenv("SINDRI_A600")) {
                    unsigned mismatch=0;
                    if(fr.dd600.size()==size_t(kDataLen)) {
                      for(int k=0;k<kDataLen;k++)mismatch+=fr.dd600[k].y!=o.y[k];
                    } else mismatch=kDataLen;
                    std::fprintf(stderr,"F600 %ld %d %zu %d %u %u %zu %.17g %.17g %d %d\n",
                      start,int(replay),f0/size_t(fpb),f,unsigned(fr.slipped),mismatch,fr.dd600.size(),
                      fr.previous600,fr.following600,fr.before600,fr.after600);
                    // Exclude slipped/re-equalized or mismatched rows, never silently attribute them.
                    if(!fr.slipped && !mismatch)for(int k=0;k<kDataLen;k++) {
                      const auto& d=fr.dd600[k];
                      if(!d.reliable && (d.phase_delta!=0 || d.freq_delta!=0 || d.tap_delta!=0))std::abort();
                      std::fprintf(stderr,"A600 %ld %d %zu %d %d %u %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
                       start,int(replay),f0/size_t(fpb),f,k,unsigned(d.reliable),d.dd2,d.gate,
                       std::norm(d.ff),std::norm(d.fb),d.phase,d.freq,d.phase_delta,d.freq_delta,d.tap_delta,std::abs(d.y-(d.ff+d.fb)));
                    }
                }
                std::fprintf(stderr,"LL592 %ld %d %zu %d %d %.17g",start,int(replay),f0/size_t(fpb),f,it,o.sigma);''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out):
    p.setup()
    for k in ('SINDRI_594_ARM','SINDRI_598_MASK','SINDRI_CIR594'):os.environ.pop(k,None)
    os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1',SINDRI_SP589='1',SINDRI_DFE591='1',SINDRI_STAGE592='1')
    for group,panel in (('target',TARGET),('fresh',FRESH)):
        for seed,snr,fam,ch,edge,null in panel:
            if null:os.environ['SINDRI_NULL_NEXT']='1'
            else:os.environ.pop('SINDRI_NULL_NEXT',None)
            for arm in ('off','on') if group=='fresh' else ('on',):
                os.environ.pop('SINDRI_A600',None)
                if arm=='on':os.environ['SINDRI_A600']='1'
                b.run(out,f'{group}-{seed}-{arm}',seed,snr,fam,ch,edge,seed,True,1)

def hashes(f):
    return [x.split()[1:] for x in f.with_suffix('.trace').read_text().splitlines() if x.startswith('H597 ')]
def summarize(out,old):
    cov=Counter()
    for f in sorted(out.glob('*-on.jsonl')):
        group,seed,_=f.stem.split('-')
        if group=='fresh':
            ref=out/f.name.replace('-on','-off')
        elif old:
            ref=old/(('target' if int(seed)<5980000 else 'fresh')+'-'+seed+'-0.jsonl')
        else:ref=None
        if ref is not None:
            assert p.rows(ref)==p.rows(f) and hashes(ref)==hashes(f)
            cov['paired_identity']+=len(p.rows(f))
        for row in p.rows(f):
            print(json.dumps(dict(kind='delivery',file=f.stem,row=row)))
        case=None;join=None;coded={};fr={};dd=defaultdict(dict);ll={};starts=[]
        def put(d,k,v):
            if k in d:assert d[k]==v,(f.stem,case,k)
            d[k]=v
        def close():
            if case is None:return
            assert join is not None and coded
            if not starts:return
            st=starts[0]
            for key,info in sorted(fr.items()):
                start,rep,blk,frame=key
                if start!=st or blk not in coded:continue
                slip,mis,n,previous,following,off1,off2=info
                if slip or mis or n!=256:
                    cov['unmatched_frame']+=1
                    continue
                cov['matched_frame']+=1
                assert key in ll and len(ll[key])==1024 and len(coded[blk])==9216
                assert set(dd[key])==set(range(256))
                c=Counter();m=defaultdict(float)
                for i,val in sorted(dd[key].items()):
                    rel,dist,gate,ff,fb,phase,freq,dp,df,dw,recon=val
                    assert recon<1e-7, (f.stem,case,key,recon)
                    l=ll[key][4*i:4*(i+1)]
                    tx=coded[blk][1024*frame+4*i:1024*frame+4*i+4]
                    if any(v==0 for v in l):c['erasure']+=1;continue
                    errors=sum((v<0)!=(t=='1') for v,t in zip(l,tx))
                    side='wrong' if errors else 'exact'
                    c[side]+=1;c['bit_errors']+=errors
                    if rel:c['rel_'+side]+=1
                    if previous>=0:
                        c['eligible_'+side]+=1
                        if previous>.25 or not rel:c['warning_'+side]+=1
                        if previous>.25:c['prior_bad_'+side]+=1
                    for name,value in [('dist_gate',dist/gate),('ff',ff),('fb',fb),('abs_phase_delta',abs(dp)),('abs_freq_delta',abs(df)),('tap_delta',dw)]:
                        m[side+'_'+name]+=value
                fingerprint=hashlib.sha256(repr((info,ll[key],sorted(dd[key].items()))).encode()).hexdigest()
                print(json.dumps(dict(kind='frame',file=f.stem,case=case,start=st,replay=rep,block=blk,frame=frame,fingerprint=fingerprint,
                   prior_probe=previous,following_probe=following,off_before=off1,off_after=off2,**c,**m)))
        for line in f.with_suffix('.trace').read_text().splitlines():
            t=line.split()
            if not t:continue
            if t[0]=='CASE':
                close();case=t[1:];join=None;coded={};fr={};dd=defaultdict(dict);ll={};starts=[]
            elif t[0]=='TR560':join=int(t[2])
            elif t[0]=='COD592':put(coded,int(t[1]),t[2])
            elif t[0]=='F600':
                key=tuple(map(int,t[1:5]));put(fr,key,(*map(int,t[5:8]),*map(float,t[8:10]),*map(int,t[10:12])))
            elif t[0]=='A600':
                key=tuple(map(int,t[1:5]));put(dd[key],int(t[5]),tuple(map(float,t[6:])))
            elif t[0]=='LL592' and t[5]=='0':put(ll,tuple(map(int,t[1:5])),tuple(map(float,t[7:])))
            elif t[0]=='AB592':
                st,rep,va,vb=map(int,t[1:5])
                if st<join-480 and rep==0 and va in (-1,0) and vb in (-1,0):starts.append(st)
        close()
    print(json.dumps(dict(kind='coverage',**cov)))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--old',type=Path);ap.add_argument('--phase',choices=('run','summarize'),required=True)
    a=ap.parse_args();o=a.out.resolve();o.mkdir(parents=True,exist_ok=True)
    if a.phase=='run':build(a.root.resolve(),o,a.prepared);run(o)
    else:summarize(o,a.old)
if __name__=='__main__':main()
