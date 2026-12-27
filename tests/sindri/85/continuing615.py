"""615: bounded one-block continuation observer. No native acceptance change.

Observe a complete data codeword AFTER the originally selected first EOM.
Hold a fixed pseudorandom eighth of physical data symbols out of the
convolutional decode, then score the re-encoded held symbols. Native A's
equalizer/phase (and optional B refinement) still see all samples: this is
held FEC evidence, NOT an independent channel estimate or payload CRC.
Shadow continuation is not delivered and never changes normal RX.
"""
import argparse, json, math, os, shutil, subprocess
from pathlib import Path
from eom555 import replace_once as r

# Independent seed clusters, same-mode successor, truncated modulation and null.
FRESH=((6150101,'awgn',36,'same'),(6150102,'poor',36,'same'),
       (6150103,'awgn',30,'decoy'),(6150104,'poor',36,'null'))
KINDS=('short','embedded','long')

TRACE=r'''
    auto trace615=[&](const std::vector<FrameRec>& ff,size_t bi,int stage,int v) {
      if(!std::getenv("SINDRI_CONT615") || m.rate!=Rate::R6400 || m.intlv!=Intlv::S || v!=0)return;
      if(ff.size()<(bi+1)*size_t(fpb))return;
      const size_t N=intlv_size(m), nb=info_bits_per_block(m);
      auto scr=scrambler_frame(4,variant_scram(v));
      std::vector<float> llr(N), train(N);
      std::vector<bool> test(N);
      size_t ns=0, lost=0, slip=0;
      for(size_t j=0;j<size_t(fpb);++j) {
        const auto& fr=ff[bi*fpb+j];
        lost+=fr.lost;slip+=fr.slipped;
        for(size_t s=0;s<size_t(kDataLen);++s) {
          const size_t i=j*kDataLen+s;
          // Freeze mask by physical symbol position, not data, SNR or outcome.
          uint32_t k=uint32_t(i)+0x6152ab37u;
          k^=k>>16;k*=0x7feb352du;k^=k>>15;k*=0x846ca68bu;k^=k>>16;
          const bool held=(k&7u)==0;ns+=held;
          if(!fr.erased.empty() && fr.erased[s])continue;
          symbol_llrs(m.rate,fr.y[s],scr[s],fr.s2.empty()?fr.sigma2:double(fr.s2[s]),&llr[4*i]);
          for(size_t b=0;b<4;++b){test[4*i+b]=held;if(!held)train[4*i+b]=llr[4*i+b];}
        }
      }
      auto word=conv_decode_tb_r34(deinterleave(train,intlv_increment(m)),nb,variant_fec(v));
      auto re=interleave(conv_encode_tb_r34(word,variant_fec(v)),intlv_increment(m));
      size_t n[2]={},bad[2]={}; double mag[2]={},err[2]={};
      for(size_t i=0;i<N;++i)if(llr[i]!=0.f) {
        const int t=test[i]; const bool mismatch=(llr[i]<0)!=(re[i]!=0);
        ++n[t];bad[t]+=mismatch;mag[t]+=std::abs(llr[i]);if(mismatch)err[t]+=std::abs(llr[i]);
      }
      long mark=find_eom(word,0);size_t nonzero=0;
      if(mark>=0)for(size_t i=size_t(mark)+32;i<word.size();++i)nonzero+=word[i];
      std::fprintf(stderr,"H615 %ld %zu %d %d %zu %zu %zu %zu %zu %zu %zu %.17g %.17g %.17g %.17g %ld %zu ",
           bu.start_sample,bi,stage,int(have_override),ns,lost,slip,n[0],bad[0],n[1],bad[1],mag[0],err[0],mag[1],err[1],mark,nonzero);
      for(auto b:word)std::fputc('0'+b,stderr);std::fputc('\n',stderr);
    };
    // Target and extent come only from the first unmodified native result.
    const char* start615=std::getenv("SINDRI_SHADOW615_START");
    const char* extent615=std::getenv("SINDRI_SHADOW615_BLOCKS");
    const bool shadow615=!read && start615 && extent615 && bu.start_sample==std::strtol(start615,nullptr,10)
        && m.rate==Rate::R6400 && m.intlv==Intlv::S && cfg.variant==0;
    const size_t limit615=shadow615?size_t(std::strtol(extent615,nullptr,10))+1:0;
'''
# Trace-only and shadow separate; at no point is the extended result promoted.
HARNESS=r'''
#include "appc_tx.h"
#include "appc_rx.h"
#include "channel.h"
#include "channel/appe_channel.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using namespace appc;
uint64_t hash615(const std::vector<float>& x) {
    uint64_t h=14695981039346656037ull;
    for(float a:x){uint32_t q;std::memcpy(&q,&a,4);h^=q;h*=1099511628211ull;}
    return h;
}
int main(int argc,char** argv) {
    if(argc!=6)return 2;
    const auto seed=std::stoull(argv[1]);std::string channel=argv[2],family=argv[4],kind=argv[5];
    ChannelConfig c;if(!channel_preset(channel,c))return 2;c.seed=seed;c.snr_db=std::stod(argv[3]);
    TxConfig tx;tx.mode={Rate::R6400,Intlv::S};tx.tail_silence_s=0;
    TxConfig nxt=tx;nxt.lead_silence_s=0;
    const size_t block=info_bits_per_block(tx.mode)/8;
    std::mt19937 g(0x61500c1du^uint32_t(seed));
    std::vector<uint8_t> whole(block+40+g()%(block/4)),second(128);
    for(auto& v:whole)v=uint8_t(g());
    for(auto& v:second)v=uint8_t(g());
    const size_t mark=32+g()%(block/4);
    std::vector<uint8_t> shorten(whole.begin(),whole.begin()+mark),embedded=whole;
    for(int i=0;i<32;++i) {
      size_t j=mark+i/8;if(i%8==0)embedded[j]=0;
      embedded[j]|=((kEom>>(31-i))&1u)<<(i%8);
    }
    std::fill(embedded.begin()+mark+4,embedded.begin()+block,0);
    auto ts=tx_symbols(tx,shorten),te=tx_symbols(tx,embedded);
    // Identical first-block symbol stream including marker and fill.
    if(ts.size()>=te.size()||!std::equal(ts.begin(),ts.end(),te.begin()))std::abort();
    const auto& bytes=kind=="short"?shorten:kind=="embedded"?embedded:whole;
    auto bb=tx_baseband(tx,bytes);
    const size_t join=bb.size(), shortlen=tx_baseband(tx,shorten).size();
    auto nb=tx_baseband(nxt,second);
    const size_t total=tx_baseband(tx,whole).size()+nb.size()+size_t(kTxRate*1.6);
    if(family=="decoy")nb.resize((kSyncLen+kModeBlockLen+4*kFrameLen)*4);
    if(family!="null")bb.insert(bb.end(),nb.begin(),nb.end());
    bb.resize(total,cf(0));
    // Use the physically common early segment for noise scaling. Whole duration
    // fixed so same-seed channel draws have the same absolute time indexing.
    const auto af=size_t(tx.lead_silence_s*kTxRate)+100,at=shortlen-100;
    auto audio=apply_channel(bb,kTxRate,c,tx.level,af,at);
    appe::Config f;f.bp_lo_hz=300;f.bp_hi_hz=2700;
    std::vector<double> filtered(audio.begin(),audio.end());
    appe::run_biquads(appe::audio_filter(f,int(kTxRate)),filtered);
    audio.assign(filtered.begin(),filtered.end());
    std::printf("INPUT %llu %s %s %s %zu %zu %zu %zu %016llx\n",
        (unsigned long long)seed,channel.c_str(),family.c_str(),kind.c_str(),audio.size(),join,
        bytes.size()*8,mark*8,(unsigned long long)hash615(audio));
    auto ref=bytes_to_bits(bytes,false);
    for(int i=31;i>=0;--i)ref.push_back((kEom>>i)&1u);
    ref.resize((ref.size()+block*8-1)/(block*8)*block*8,0);
    std::printf("REF ");for(auto b:ref)std::putchar('0'+b);std::puts("");
    RxConfig cfg;cfg.busy_recovery=RxConfig::BusyRecovery::probes;
    const auto out=decode_audio(audio,kTxRate,cfg);
    for(const auto& b:out) {
        bool first=std::abs(b.start_sample-long(tx.lead_silence_s*kTxRate))<=120;
        bool following=family=="same" && std::abs(b.start_sample-long(join))<=120;
        bool exact=(first||following)&&b.eom_seen&&b.bits.size()==(first?bytes:second).size()*8&&b.bytes==(first?bytes:second);
        bool prefix=first&&b.bits.size()<=bytes.size()*8&&std::equal(b.bits.begin(),b.bits.end(),ref.begin());
        std::printf("DEL %ld %s %d %d %zu %d %d %d %d %zu %d %d %d",
           b.start_sample,mode_name(b.mode).c_str(),int(b.eom_seen),int(b.clean),b.bits.size(),
           int(first),int(following),int(exact),int(b.second_pass),b.blocks.size(),int(prefix),b.frames,b.variant);
        for(const auto& v:b.blocks)std::printf(" %.17g %.17g %.17g %d",v.raw_ber,v.soft_ber,v.snr_db,v.erased);
        std::printf(" ");for(auto bit:b.bits)std::putchar('0'+bit);std::puts("");
    }
}
'''

def build(root,out):
    src=out/'source';shutil.copytree(root/'third_party/m110b-appc/src',src)
    # Use actual public current probe-assisted overlay, unchanged normal path.
    p=(root/'tests/sindri/85/current.patch').read_text()
    p=p.replace('a/third_party/m110b-appc/src/','a/').replace('b/third_party/m110b-appc/src/','b/')
    subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=src,input=p,text=True,check=True)
    f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'    double prev_sigma2 = -1;',TRACE+'\n    double prev_sigma2 = -1;')
    s=r(s,'      // A timing-slip frame\'s erasure positions are settled by the block decoder.',
        '      trace615(frames,f0/size_t(fpb),0,locked);\n      // A timing-slip frame\'s erasure positions are settled by the block decoder.')
    old='''      if (e >= 0) {
        eom_at = e;
        end_reason = "eom";
        break;
      }
      if (pending_end) {'''
    new='''      if (e >= 0) {
        eom_at = e;
        end_reason = "eom";
        if (!shadow615 || bu.blocks.size()>=limit615) break;
      }
      if (shadow615 && bu.blocks.size()>=limit615) break;
      if (pending_end) {'''
    s=r(s,old,new)
    s=r(s,'      auto worst = [](const std::vector<BlockReport>& bl) {','''      if(std::getenv("SINDRI_CONT615")) {
        for(size_t i=0;i<passes.back().available()/size_t(fpb);++i)trace615(passes.back().frames,i,3,vB);
      }
      auto worst = [](const std::vector<BlockReport>& bl) {''')
    f.write_text(s)
    h=out/'harness.cpp';h.write_text(HARNESS)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
        '-I'+str(root/'third_party/m110-modem/src'),*map(str,sorted(src.glob('*.cpp'))),str(h),'-o',str(out/'native')],check=True)

def parse(f):
    lines=f.read_text().splitlines()
    inp=lines[0].split();ref=lines[1].split()[1]
    dels=[x.split()[1:] for x in lines[2:] if x.startswith('DEL ')]
    assert all(len(x)>=13 for x in dels)
    return inp,ref,dels

def run(out):
    env={k:v for k,v in os.environ.items() if not k.startswith(('SINDRI_','APPC_'))}
    for seed,ch,snr,fam in FRESH:
        for kind in KINDS:
            tag=f'{seed}-{kind}'; cmd=[out/'native',str(seed),ch,str(snr),fam,kind]
            def arm(a,e):
                with (out/f'{tag}-{a}.txt').open('w') as f,(out/f'{tag}-{a}.trace').open('w') as t:
                    subprocess.run(cmd,env=e,stdout=f,stderr=t,check=True,timeout=120)
            arm('native',env);e=dict(env,SINDRI_CONT615='1');arm('trace',e)
            assert (out/f'{tag}-native.txt').read_bytes()==(out/f'{tag}-trace.txt').read_bytes(),tag
            _,_,ds=parse(out/f'{tag}-native.txt')
            first=next((x for x in ds if x[5]=='1' and x[1]=='6400S' and x[2]=='1' and x[12]=='0'),None)
            if first and first[9]=='1':
                arm('shadow',dict(e,SINDRI_SHADOW615_START=first[0],SINDRI_SHADOW615_BLOCKS=first[9]))
            print(tag,'trace identity; shadow',bool(first and first[9]=='1'),flush=True)

def observations(out,tag,arm,st,ref,nb=6912):
    p=out/f'{tag}-{arm}.trace'
    rows=[]
    if not p.exists():return rows
    for line in p.read_text().splitlines():
        t=line.split()
        if not t or t[0]!='H615' or int(t[1])!=st:continue
        bi,stage,ov,ns,lost,slip,n0,b0,n1,b1=map(int,t[2:12])
        m0,e0,m1,e1=map(float,t[12:16]);mark,fill=map(int,t[16:18]);word=t[18]
        assert len(word)==nb and set(word)<=set('01')
        # Fixed diagnostic qualification: held coverage, hard and weighted
        # errors; real terminal marker with exactly zero fill in this block.
        hard=b1/n1 if n1 else 1.;soft=e1/m1 if m1 else 1.
        qualifies=n1>=.75*ns*4 and hard<=.03 and soft<=.01 and mark>=0 and not fill
        truth=ref[bi*nb:(bi+1)*nb];err=sum(a!=b for a,b in zip(word,truth)) if len(truth)==nb else None
        rows.append(dict(block=bi,stage=stage,override=ov,held=n1,mask=ns*4,lost=lost,slip=slip,
                         train=b0/n0 if n0 else 1.,train_soft=e0/m0 if m0 else 1.,hard=hard,soft=soft,marker=mark,fill=fill,qualifies=qualifies,truth_errors=err))
    return rows

def summarize(out):
    for p in sorted(out.glob('*-native.txt')):
        tag=p.name.removesuffix('-native.txt');inp,ref,ds=parse(p)
        assert p.read_bytes()==(out/f'{tag}-trace.txt').read_bytes()
        first=next((x for x in ds if x[5]=='1'),None)
        follows=sum(x[6]=='1' and x[3]=='1' and x[7]=='1' for x in ds)
        extra=sum(x[5]=='0' and x[6]=='0' and x[3]=='1' for x in ds)
        d=dict(tag=tag,inp=inp[1:],first=first[:13] if first else None,following=follows,extra=extra)
        if first:
            st=int(first[0]);d['trace']=observations(out,tag,'trace',st,ref)
            sp=out/f'{tag}-shadow.txt'
            if sp.exists():
                si,sref,sds=parse(sp);assert si==inp and sref==ref
                d['shadow']=observations(out,tag,'shadow',st,ref)
                d['shadow_same_start']=[x[:13] for x in sds if x[0]==first[0]]
        print(json.dumps(d))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--summarize',action='store_true');a=ap.parse_args()
    a.out=a.out.resolve()
    if a.summarize:summarize(a.out)
    else:
        a.out.mkdir(parents=True,exist_ok=False);build(a.root.resolve(),a.out);run(a.out)
