"""605: trace independent code-probe presence, actual misleading legal headers.
No change to receiver gates, choices, or override behavior.
"""
import argparse,os,shutil,subprocess
from pathlib import Path
import mode604 as prev
import quality586 as p
import physical560 as b
import passA600 as pa
from eom555 import replace_once as r

# True mode, intentionally misleading legal initial header. Same-mode and
# wrong-header arms share deterministic data, noise/channel seeds, frame count.
FRESH=((6050101,36,'decoy','awgn','quietblock',True,'3200VS','3200M'),
       (6050102,36,'decoy','poor','quietblock',True,'3200VS','6400S'),
       (6050103,36,'decoy','poor','quietblock',True,'6400S','3200VS'),
       (6050104,36,'3200','awgn','boundary',False,'6400S','6400VL'))

def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src';f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'    std::vector<cd> pilot7_604,pilot8_604;',r'''
    std::vector<cd> sync605;
    if(trace604&&std::getenv("SINDRI_PRES605"))
        probe_fit(r,k_sync,int(ref_off),psk_seq(std::vector<uint8_t>(kSyncSyms.begin(),kSyncSyms.end())),&sync605);
    std::vector<cd> pilot7_604,pilot8_604;''')
    s=r(s,'            const long sample604=long(std::llround(double(origin+start2+k*kSps+2*eq.off)*rate/kFs));',r'''
            if(std::getenv("SINDRI_PRES605")&&frame_in_super>=9&&frame_in_super<=14) {
                const auto known605=probe_seq(+1);
                // Existing mode-independent sync template with one free
                // complex gain, native nominal coordinate and +/-2 timing.
                double presence=0;
                if(!sync605.empty()) {
                    long pk=k_sync+kSyncLen+kModeBlockLen+long(frame_in_super)*kDataLen+long(frame_in_super-1)*kProbeLen;
                    for(int d=-2;d<=2;++d)presence=std::max(presence,template_fit(r,pk,int(ref_off)+d,known605,sync605,nullptr));
                }
                // Independent within-probe train first 20 symbols, hold
                // final 11, no refitted gain/lag or payload decisions.
                std::vector<cd> train605(known605.begin(),known605.begin()+20),g605;
                double fit=probe_fit(r,k,eq.off,train605,&g605);
                double xx=0,err=0; int n=0;
                if(g605.size()==13)for(long j=2*(k+20)+eq.off+6;j<=2*(k+30)+eq.off-6;++j) {
                    if(j<0||j>=long(r.size()))continue;
                    cd pred=0;
                    for(int u=0;u<13;++u) {
                        long q=j-eq.off-(u-6);
                        if(q&1)continue;
                        long z=q/2-k;
                        if(z>=0&&z<31)pred+=g605[u]*known605[size_t(z)];
                    }
                    cd v(r[j]);xx+=std::norm(v);err+=std::norm(v-pred);++n;
                }
                double held=xx>0&&n==9?1.-err/xx:-100.;
                std::fprintf(stderr,"R605 %ld %d %d %d %.17g %.17g %.17g %d\n",
                    start604,int(replay604),int(have_override),frame_in_super,presence,fit,held,n);
            }
            const long sample604=long(std::llround(double(origin+start2+k*kSps+2*eq.off)*rate/kFs));''')
    f.write_text(s)
    f=src/'appc_tx.cpp';s=f.read_text()
    s=r(s,'  const auto mb = mode_block(m);\n  for (size_t i=0;i<mb.size();++i) {',r'''
  const auto mb = mode_block(m);
  auto initial605=mb;
  if(const char* v=std::getenv("SINDRI_RENDER_HEADER605")) {
      Mode fake;
      std::string name(v);
      if(name=="3200M")fake={Rate::R3200,Intlv::M};
      else if(name=="6400S")fake={Rate::R6400,Intlv::S};
      else if(name=="3200VS")fake={Rate::R3200,Intlv::VS};
      else if(name=="6400VL")fake={Rate::R6400,Intlv::VL};
      else std::abort();
      const auto h=mode_block(fake);
      for(size_t i=32;i<71;++i)initial605[i]=h[i];
  }
  for (size_t i=0;i<mb.size();++i) {''')
    s=r(s,'out.push_back(psk8((mb[i]+d)&7));','out.push_back(psk8((initial605[i]+d)&7));')
    f.write_text(s)
    f=out/'source/paired.cpp';s=f.read_text()
    s=r(s,'        if (continuous) {\n          auto bb = tx_baseband(tx, payload);',r'''
        if(const char* header=std::getenv("SINDRI_HEADER605")) {
            if(setenv("SINDRI_RENDER_HEADER605",header,1))std::abort();
        }
        if (continuous) {
          auto bb = tx_baseband(tx, payload);''')
    s=r(s,'        std::vector<double> filtered(audio.begin(), audio.end());',r'''
        unsetenv("SINDRI_RENDER_HEADER605");
        std::vector<double> filtered(audio.begin(), audio.end());''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out,old):
    for k in list(os.environ):
        if k.startswith('SINDRI_'):os.environ.pop(k)
    p.setup();os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1',SINDRI_DD601='0',SINDRI_MODE604='1',SINDRI_PRES605='1')
    os.environ['SINDRI_NULL_NEXT']='1'
    b.run(out,'target-6000201-native',6000201,36,'decoy','poor','quietblock',6000201,True,1)
    if old:
        q=out/'target-6000201-native.jsonl';ref=old/'target-6000201-0-1.jsonl'
        assert p.rows(q)==p.rows(ref) and pa.hashes(q)==pa.hashes(ref)
    for seed,snr,fam,ch,edge,null,mode,fake in FRESH:
        if null:os.environ['SINDRI_NULL_NEXT']='1'
        else:os.environ.pop('SINDRI_NULL_NEXT',None)
        os.environ.update(SINDRI_FIRST604=mode,SINDRI_LONG604='1')
        for hdr in ('native','wrong'):
            os.environ.pop('SINDRI_HEADER605',None)
            if hdr=='wrong':os.environ['SINDRI_HEADER605']=fake
            for trace in (0,1):
                os.environ.pop('SINDRI_PRES605',None)
                if trace:os.environ['SINDRI_PRES605']='1'
                b.run(out,f'fresh-{seed}-{hdr}-{trace}',seed,snr,fam,ch,edge,seed,True,1)
            q=out/f'fresh-{seed}-{hdr}-1.jsonl';ref=out/f'fresh-{seed}-{hdr}-0.jsonl'
            assert p.rows(q)==p.rows(ref) and pa.hashes(q)==pa.hashes(ref)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--old',type=Path);a=ap.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    build(a.root.resolve(),out,a.prepared.resolve() if a.prepared else None);run(out,a.old)
if __name__=='__main__':main()
