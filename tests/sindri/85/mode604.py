"""604: actual Appendix C mode-selection and override provenance; trace only.
Known transmitter mode stays in synthetic scorer, never in receiver.
"""
import argparse,json,os,shutil,subprocess
from pathlib import Path
import dd601 as prev
import quality586 as p
import physical560 as b
import passA600 as pa
from eom555 import replace_once as r

TARGET=((6000201,36,'decoy','poor','quietblock',True), (5910301,30,'3200','poor','quiet64',False))
# Genuine true-alternative longer transmissions have enough frames for code
# probe 14, and no artificially embedded EOM. Fresh 6400S controls too.
FRESH=((6040101,36,'decoy','poor','quietblock',True,'6400S'),
       (6040102,36,'decoy','poor','quietblock',True,'3200VS'),
       (6040103,36,'3200','awgn','boundary',False,'3200VS'))

def build(root,out,prepared):
    if prepared:shutil.copytree(prepared/'source',out/'source')
    else:prev.build(root,out,None)
    src=out/'source/third_party/m110b-appc/src'; f=src/'appc_rx.cpp';s=f.read_text()
    s=r(s,'    Mode override_mode;\n    bool have_override = false;',r'''
    const bool trace604=!read&&std::getenv("SINDRI_MODE604");
    const long start604=long(std::llround(double(origin+n0)*rate/kFs));
    const bool replay604=cfg.research_skip_start==start604;
    Mode override_mode;
    bool have_override = false;''')
    s=r(s,'    Eq eq;\n    eq.init(cfg.ffe_pre',r'''
    std::vector<cd> pilot7_604,pilot8_604;
    int base7_604=0,base8_604=0; double fit7_604=0,fit8_604=0,cal604=-100;
    Eq eq;
    eq.init(cfg.ffe_pre''')
    s=r(s,'        double e = train(t, r, k, psk_seq(s));\n        if (e < best)',r'''
        double e = train(t, r, k, psk_seq(s));
        if(trace604)std::fprintf(stderr,"D604 %ld %d %d %d %d %.17g %.17g %.17g\n",
            start604,int(replay604),int(have_override),b,cand,e,t.phase,t.freq);
        if (e < best)''')
    s=r(s,'    bool from_header = true;\n    if (cfg.force_mode)',r'''
    if(trace604)std::fprintf(stderr,"H604 %ld %d %d %d %d %d %d %d %.17g %.17g %.17g\n",
      start604,int(replay604),int(have_override),rc,ic,dv[0],dv[1],dv[2],dmargin,eq.phase,eq.freq);
    bool from_header = true;
    if (cfg.force_mode)''')
    s=r(s,'    Burst bu;\n    bu.mode = m;',r'''
    if(trace604)std::fprintf(stderr,"M604 %ld %d %d %s %d\n",
      start604,int(replay604),int(have_override),mode_name(m).c_str(),int(from_header));
    Burst bu;
    bu.mode = m;''')
    s=r(s,'        int got = (ep <= em) ? +1 : -1;\n        ++bu.probes;',r'''
        int got = (ep <= em) ? +1 : -1;
        if(trace604&&bu.frames<14) {
            // Fit mode-independent probe 7; forecast held probe 8, then
            // fit probe 8 and forecast 9..14 without refitting or decision use.
            // Strict existing .40 support floor: unknown otherwise.
            if(frame_in_super==7) {
                base7_604=eq.off;fit7_604=probe_fit(r,k,eq.off,probe_seq(-1),&pilot7_604);
            }
            if(frame_in_super==8) {
                if(!pilot7_604.empty())cal604=match560(r,k,base7_604,probe_seq(+1),pilot7_604).fixed;
                base8_604=eq.off;fit8_604=probe_fit(r,k,eq.off,probe_seq(+1),&pilot8_604);
            }
            double plus=-100,minus=-100;
            if(frame_in_super>=9&&!pilot8_604.empty()) {
                plus=match560(r,k,base8_604,probe_seq(+1),pilot8_604).fixed;
                minus=match560(r,k,base8_604,probe_seq(-1),pilot8_604).fixed;
            }
            const long sample604=long(std::llround(double(origin+start2+k*kSps+2*eq.off)*rate/kFs));
            std::fprintf(stderr,"P604 %ld %d %d %d %ld %d %d %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %d %.17g %.17g %.17g %.17g %.17g\n",
                start604,int(replay604),int(have_override),frame_in_super,sample604,expect,got,ep,em,
                eq_start.phase,eq.phase,eq_start.freq,eq.freq,tp.phase,tm.phase,eq.off,
                fit7_604,cal604,fit8_604,plus,minus);
        }
        ++bu.probes;''')
    s=r(s,'          if (cur >= 2 && best == 0 && nbest == 1) {',r'''
          if(trace604)std::fprintf(stderr,"O604 %ld %d %s %d %s %d %d %d\n",
              start604,int(replay604),mode_name(m).c_str(),cur,mode_name(bm).c_str(),best,nbest,
              int(cur>=2&&best==0&&nbest==1));
          if (cur >= 2 && best == 0 && nbest == 1) {''')
    f.write_text(s)
    f=out/'source/paired.cpp';s=f.read_text()
    s=r(s,'    tx.mode = {Rate::R6400, Intlv::S};',r'''
    tx.mode = {Rate::R6400, Intlv::S};
    const char* f604=std::getenv("SINDRI_FIRST604");
    const bool alt604=f604&&std::string(f604)=="3200VS";
    if(alt604)tx.mode={Rate::R3200,Intlv::VS};
    const bool long604=std::getenv("SINDRI_LONG604");''')
    s=r(s,'      const size_t length = edge == "shortfill" ? block-4 : block+20+suffix;',r'''
      const size_t length = alt604&&long604 ? 6*block+20+suffix :
                            edge == "shortfill" ? block-4 : block+20+suffix;''')
    s=r(s,'      for (const std::string label : {"ordinary", "earlier_block"}) {',r'''
      for (const std::string label : {std::string("ordinary"),long604?std::string("true_long"):std::string("earlier_block")}) {''')
    s=r(s,'        } else if(twin) {\n          payload.resize(twin_pos);','        } else if(twin && label=="ordinary") {\n          payload.resize(twin_pos);')
    s=r(s,'        score(fixture.c_str(), channel, audio, payload,',r'''
        if(std::getenv("SINDRI_MODE604")) {
            std::fprintf(stderr,"T604 %s %zu %zu %s",mode_name(tx.mode).c_str(),payload.size()*8,join,fixture.c_str());
            for(int i=9;i<=14;++i)std::fprintf(stderr," %d",probe_sign(tx.mode,i));
            std::fputc('\n',stderr);
        }
        score(fixture.c_str(), channel, audio, payload,''')
    s=r(s,'    const bool first_exact = initial && initial->eom_seen',r'''
    if(std::getenv("SINDRI_MODE604"))
      for(const auto& v:bursts)
        std::fprintf(stderr,"B604 %ld %s %d %d %zu\n",v.start_sample,mode_name(v.mode).c_str(),int(v.clean),int(v.eom_seen),v.bits.size());
    const bool first_exact = initial && initial->eom_seen''')
    f.write_text(s)
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(out/'source/paired.cpp'),'-o',str(out/'paired')],check=True)

def run(out,old):
    for k in list(os.environ):
        if k.startswith('SINDRI_'):os.environ.pop(k)
    p.setup()
    os.environ.update(SINDRI_Q586='1',SINDRI_HASH597='1')
    for group,panel in [('target',[(*z,'6400S') for z in TARGET]),('fresh',FRESH)]:
        for seed,snr,fam,ch,edge,null,mode in panel:
            if null:os.environ['SINDRI_NULL_NEXT']='1'
            else:os.environ.pop('SINDRI_NULL_NEXT',None)
            os.environ.pop('SINDRI_FIRST604',None);os.environ.pop('SINDRI_LONG604',None)
            if group=='fresh':
                os.environ.update(SINDRI_FIRST604=mode,SINDRI_LONG604='1')
            for mask in (0,2):
                os.environ['SINDRI_DD601']=str(mask)
                for trace in (0,1) if group=='fresh' else (1,):
                    os.environ.pop('SINDRI_MODE604',None)
                    if trace:os.environ['SINDRI_MODE604']='1'
                    b.run(out,f'{group}-{seed}-{mask}-{trace}',seed,snr,fam,ch,edge,seed,True,1)
                q=out/f'{group}-{seed}-{mask}-1.jsonl'
                if group=='target' and old:
                    ref=old/f'target-{seed}-{mask}.jsonl'
                elif group=='fresh':
                    ref=out/f'{group}-{seed}-{mask}-0.jsonl'
                else:ref=None
                if ref is not None:assert p.rows(q)==p.rows(ref) and pa.hashes(q)==pa.hashes(ref),(q,ref)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prepared',type=Path);ap.add_argument('--old',type=Path)
    a=ap.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    build(a.root.resolve(),out,a.prepared.resolve() if a.prepared else None);run(out,a.old)
if __name__=='__main__':main()
