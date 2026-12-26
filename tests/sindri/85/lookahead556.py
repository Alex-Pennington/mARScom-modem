"""Exploratory one-block EOM continuation on zero-rich/boundary controls.

Preserve original acquisition and following results. At most one replay per
clean 6400S report, only skip that report's marker at its sample start.
Do not veto zero-rich endpoints without independently decoded continuation.
No truth bits, expected length or join location in the receiver decision.
No production changes. Not yet tested on the full frozen 72 primary panel.
"""
import argparse
import os
from pathlib import Path
import subprocess
from eom555 import build, replace_once, summary

def compile_probe(root,out):
    build(root,out,compile_now=False)
    work=out/'source'
    src=work/'third_party/m110b-appc/src'
    f=src/'appc_rx.h'
    s=f.read_text()
    s=replace_once(s,'bool dense_eom_experiment = false;', '''bool dense_eom_experiment = false;
  long research_skip_start = -1, research_skip_marker = -1;
  size_t research_block_limit = 0;''')
    f.write_text(s)
    f=src/'appc_rx.cpp'
    s=f.read_text()
    s=replace_once(s,'const char* pass = "U") {','const char* pass = "U", long skip = -1) {')
    s=replace_once(s,'const bool reject = dense && probe == 64 && ones >= 16;',
        'const bool reject = (dense && probe == 64 && ones >= 16) || i-31 == skip;')
    for tag in ('"A"','"B"','"A-redecode"'):
        s=replace_once(s, 'cfg.dense_eom_experiment, '+tag+')',
            'cfg.dense_eom_experiment, '+tag+', !read && cfg.research_skip_start == bu.start_sample ? cfg.research_skip_marker : -1)')
    s=replace_once(s,'''      if (pending_end) {
        end_reason = "signal_lost";
        break;
      }
    }

    // ---- second pass''','''      if (!read && cfg.research_skip_start == bu.start_sample &&
          cfg.research_block_limit && frames.size()/size_t(fpb) >= cfg.research_block_limit) {
        end_reason="research_limit";
        break;
      }
      if (pending_end) {
        end_reason = "signal_lost";
        break;
      }
    }

    // ---- second pass''')
    f.write_text(s)
    f=work/'paired.cpp'
    s=f.read_text()
    start=s.index('    // Transactional offline repair:')
    stop=s.index('    const double cpu_ms',start)
    s=s[:start]+'''    if (std::getenv("SINDRI_CONTINUATION")) {
      for (size_t j=0;j<bursts.size();++j) {
        auto& b=bursts[j];
        if (!b.clean || !b.eom_seen || b.mode.rate!=Rate::R6400 ||
            b.mode.intlv!=Intlv::S || b.variant!=0) continue;
        // Do not chase a new burst detected directly at a consistent
        // endpoint. A half-block gap is a conservative admission screen,
        // not itself evidence of continuation.
        const double half_block_s=0.5*intlv_frames(b.mode.intlv)*kFrameLen/2400.0;
        if (!b.research_dense && j+1<bursts.size() &&
            bursts[j+1].start_s < b.end_s+half_block_s) continue;
        if (b.research_dense) b.clean=false;
        RxConfig probe=cfg;
        probe.dense_eom_experiment=true;
        probe.research_skip_start=b.start_sample;
        probe.research_skip_marker=long(b.bits.size());
        probe.research_block_limit=b.blocks.size()+1;
        const auto replay=decode_audio(audio,kTxRate,probe);
        int n=0; const Burst* unique=nullptr;
        for (const auto& a:replay) {
          if (a.start_sample!=b.start_sample || a.mode.rate!=b.mode.rate ||
              a.mode.intlv!=b.mode.intlv || a.variant!=b.variant ||
              !a.clean || !a.eom_seen || !a.research_agree || a.research_dense ||
              a.bits.size()<b.bits.size()+32 ||
              a.blocks.size()<b.blocks.size() || a.blocks.size()>b.blocks.size()+1 ||
              a.end_s<a.start_s || (j+1<bursts.size() && a.end_s>bursts[j+1].start_s))
            continue;
          if (!std::equal(b.bits.begin(),b.bits.end(),a.bits.begin())) continue;
          uint32_t marker=0;
          for (size_t k=b.bits.size();k<b.bits.size()+32;++k) marker=(marker<<1)|a.bits[k];
          if (marker!=kEom) continue;
          ++n; unique=&a;
        }
        if(n==1) {
          std::fprintf(stderr,"CONTINUATION %zu %zu\\n",b.bits.size(),unique->bits.size());
          b=*unique;
        }
      }
    }
'''+s[stop:]
    f.write_text(s)
    cmd=[os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
        '-I'+str(src),'-I'+str(root/'third_party/m110-modem/src'),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(out/'paired')]
    subprocess.run(cmd,check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    compile_probe(args.root.resolve(),out)
    # Disjoint zero-rich/shortfill seeds; both ordinary and marker controls,
    # two seeds per shape, two channels, all three acquisition policies.
    for channel,start in [('awgn',5560001),('poor',5561001)]:
        for i,edge in enumerate(('quiet64','quietblock','boundary','shortfill')):
            seed=start+100*i
            print(channel,edge,flush=True)
            for arm in ('baseline','continuation'):
                env=dict(os.environ,SINDRI_EOM_TRACE='1',SINDRI_TRIALS='2',
                         SINDRI_EDGE=edge,SINDRI_CHANNEL=channel)
                for v in ('SINDRI_DENSE','SINDRI_REPAIR','SINDRI_CONTINUATION'):env.pop(v,None)
                if arm=='continuation':env['SINDRI_CONTINUATION']='1'
                with (out/f'{arm}-{seed}.jsonl').open('w') as f,(out/f'{arm}-{seed}.trace').open('w') as t:
                    subprocess.run([out/'paired','36',str(seed),'3200'],env=env,stdout=f,stderr=t,check=True)
            summary(out,[('3200',36,seed)],'continuation',2)
if __name__=='__main__':main()
