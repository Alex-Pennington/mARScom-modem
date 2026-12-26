#!/usr/bin/env python3
"""Bounded, offline #85 EOM attribution using exclusively public kit sources.

Run from a public checkout:
 python tests/sindri/85/eom555.py --root . --out /tmp/eom555 --phase primary
Use a new output directory. The patch is applied only to a copied source tree.
No production changes. Experimental dense suffix test uses the already
documented historical 16/64 rule, without restoring a contradicted endpoint.
The receiver never sees the expected payload or join.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import statistics

PRIMARY = [('3200', 24 + 3*i, 3400001 + 1000*i) for i in range(3)]
CONTROLS = [('6400', 27 + 3*i, 3600001 + 1000*i) for i in range(3)] + [('decoy', 24, 3500001)]
TARGETS = {3400001,3401012,3402004,3402005,3402006,3402009,3402011}

def replace_once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a,b)

def build(root, out, compile_now=True):
    work = out / 'source'
    src = work/'third_party/m110b-appc/src'
    shutil.copytree(root/'third_party/m110b-appc/src', src)
    kit = root/'tests/sindri/85'
    with (kit/'current.patch').open() as f:
        subprocess.run(['patch','-s','-F0','-p1'],cwd=work,stdin=f,check=True)
    hdr = src/'appc_rx.h'
    hdr.write_text(replace_once(replace_once(hdr.read_text(), 'bool clean = false;', 'bool clean = false;\n  bool research_dense = false, research_agree = false;'), 'BusyRecovery busy_recovery = BusyRecovery::off;',
        'BusyRecovery busy_recovery = BusyRecovery::off;\n  bool dense_eom_experiment = false;'))
    rx = src/'appc_rx.cpp'
    s = rx.read_text()
    s = replace_once(s,'long find_eom(const std::vector<uint8_t>& bits, long from) {',
        'long find_eom(const std::vector<uint8_t>& bits, long from, bool dense = false, const char* pass = "U") {')
    s = replace_once(s,'if (i - start >= 31 && reg == kEom && i - 31 >= from - 31) return i - 31;',
        '''if (i - start >= 31 && reg == kEom && i - 31 >= from - 31) {
      const auto tail = bits.size() - size_t(i+1);
      const auto probe = std::min(size_t(64), tail);
      const auto ones = std::count(bits.begin()+i+1, bits.begin()+i+1+probe, uint8_t(1));
      const bool reject = dense && probe == 64 && ones >= 16;
      if (std::getenv("SINDRI_EOM_TRACE"))
        std::fprintf(stderr,"MARK %s %ld %zu %zu %ld %d\\n", pass, i-31, bits.size(), probe, long(ones), int(reject));
      if (!reject) return i - 31;
    }''')
    # Scope to fixed standard variant, buffered coded bursts only.
    for old, new in [
          ('find_eom(bitsB, from)', 'find_eom(bitsB, from, !read && cfg.variant == 0 && cfg.dense_eom_experiment, "B")'),
          ('find_eom(all_bits, 0)', 'find_eom(all_bits, 0, !read && cfg.variant == 0 && cfg.dense_eom_experiment, "A-redecode")'),
          ('find_eom(all_bits, from)', 'find_eom(all_bits, from, !read && cfg.variant == 0 && cfg.dense_eom_experiment, "A")')]:
        s = replace_once(s,old,new)
    s = replace_once(s, '      if (takeB) {',
        """      // Compare both complete decoded payloads and the zero-fill evidence
      // before pass selection; this is a conservative replay-only check.
      if (eom_at >= 0 && eom_at == eomB) {
        const auto n = size_t(eom_at);
        const auto zeros = [n](const std::vector<uint8_t>& bits) {
          return bits.size() >= n+32 &&
            std::all_of(bits.begin()+n+32,bits.end(),[](uint8_t b){return b==0;});
        };
        bu.research_agree = zeros(all_bits) && zeros(bitsB) &&
            std::equal(all_bits.begin(),all_bits.begin()+n,bitsB.begin());
      }
      if (takeB) {""")
    s = replace_once(s, '    if (eom_at >= 0) all_bits.resize(size_t(eom_at));',
        """    if (!read && cfg.variant == 0 && m.rate != Rate::R12800 && eom_at >= 0) {
      const auto j=size_t(eom_at)+32;
      bu.research_dense = all_bits.size() >= j+64 &&
          std::count(all_bits.begin()+j,all_bits.begin()+j+64,uint8_t(1)) >= 16;
    }
    if (eom_at >= 0) all_bits.resize(size_t(eom_at));""")
    rx.write_text(s)
    h = (kit/'paired.cpp').read_text()
    h = replace_once(h,'const auto cpu_start = std::clock();', '''cfg.dense_eom_experiment = std::getenv("SINDRI_DENSE") != nullptr;
    if (std::getenv("SINDRI_EOM_TRACE"))
      std::fprintf(stderr,"CASE %s %llu %d %zu\\n",test,(unsigned long long)channel.seed,arm,first.size()*8);
    const auto cpu_start = std::clock();''')
    h = replace_once(h, 'const auto bursts = decode_audio(audio, kTxRate, cfg);',
        """auto bursts = decode_audio(audio, kTxRate, cfg);
    // Transactional offline repair: retain the original acquisition/report
    // list, and veto only its clean reports with contradicted zero fill.
    // Do not let the new veto relax the busy override or enable retries.
    if (std::getenv("SINDRI_REPAIR")) {
      bool retry = false;
      for (const auto& b : bursts) retry |= b.clean && b.research_dense;
      if (retry) {
        cfg.dense_eom_experiment = true;
        const auto alternatives = decode_audio(audio,kTxRate,cfg);
        for (size_t j=0; j<bursts.size(); ++j) {
          auto& b=bursts[j];
          if (!b.clean || !b.research_dense) continue;
          b.clean=false;  // veto, not a repair
          const auto eligible = [&](const Burst& a) {
            if (a.start_sample != b.start_sample || a.mode.rate != b.mode.rate ||
                a.mode.intlv != b.mode.intlv || a.variant != b.variant ||
                !a.clean || !a.eom_seen || a.research_dense || !a.research_agree ||
                a.bits.size() < b.bits.size()+32 ||
                a.blocks.size() < b.blocks.size() || a.blocks.size() > b.blocks.size()+1 ||
                a.end_s < b.start_s || (j+1<bursts.size() && a.end_s>bursts[j+1].start_s))
              return false;
            if (!std::equal(b.bits.begin(),b.bits.end(),a.bits.begin())) return false;
            uint32_t marker=0;
            for(size_t k=b.bits.size(); k<b.bits.size()+32; ++k) marker=(marker<<1)|a.bits[k];
            return marker == kEom;
          };
          const Burst* unique=nullptr;
          int n=0;
          for (const auto& a : alternatives) if (eligible(a)) { unique=&a; ++n; }
          if (n==1) {
            if (std::getenv("SINDRI_EOM_TRACE"))
              std::fprintf(stderr,"REPAIR %zu %zu\\n",b.bits.size(),unique->bits.size());
            b=*unique;
          } else if (std::getenv("SINDRI_EOM_TRACE")) {
            std::fprintf(stderr,"VETO %zu %d\\n",b.bits.size(),n);
          }
        }
      }
    }""")
    h = replace_once(h, 'const bool aligned = initial && initial->bits.size() % 8 == 0;',
        '''const bool aligned = initial && initial->bits.size() % 8 == 0;
    const auto truth = bytes_to_bits(first, false);
    long diff = -1;
    size_t shared_errors = 0;
    if (initial) {
      for (size_t j=0; j<std::min(initial->bits.size(),truth.size()); ++j)
        if (initial->bits[j] != truth[j]) { if (diff<0) diff=long(j); ++shared_errors; }
    }
    const auto embedded = [&] {
      uint32_t r=0;
      for (size_t j=0; j<truth.size(); ++j) {
        r=(r<<1)|truth[j];
        if (j>=31 && r==kEom) return long(j)-31;
      }
      return -1L;
    }();
    if (std::getenv("SINDRI_EOM_TRACE"))
      std::fprintf(stderr,"SCORE %zu %ld %ld %zu %d %d %d %d\\n",
        initial ? initial->bits.size() : 0, embedded, diff, shared_errors,
        int(first_exact),int(initial && initial->clean),int(second_exact),int(following && following->clean));''')
    h = replace_once(h, 'trial < 12', 'trial < (std::getenv("SINDRI_TRIALS") ? std::atoi(std::getenv("SINDRI_TRIALS")) : 12)')
    h = replace_once(h, 'const size_t length = block + 20 + suffix;',
        """const std::string edge = std::getenv("SINDRI_EDGE") ? std::getenv("SINDRI_EDGE") : "";
      const size_t length = edge == "shortfill" ? block-4 : block+20+suffix;""")
    h = replace_once(h, 'if (label == "earlier_block") insert_marker(payload, 8 + rng() % (block / 4));',
        """if (label == "earlier_block") {
          const auto random_offset=8+rng()%(block/4);
          const auto marker=edge=="boundary" ? block-6 : random_offset;
          insert_marker(payload,marker);
          if (edge=="quiet64") std::fill(payload.begin()+marker+4,payload.begin()+marker+12,0);
          if (edge=="quietblock") std::fill(payload.begin()+marker+4,payload.begin()+block,0);
        }""")
    h = replace_once(h, 'channel_preset("poor", channel);',
        'channel_preset(std::getenv("SINDRI_CHANNEL") ? std::getenv("SINDRI_CHANNEL") : "poor", channel);')
    harness = work/'paired.cpp' 
    harness.write_text(h)
    cmd = [os.getenv('CXX','g++'),'-std=c++17','-O3','-DCURRENT_RX','-pthread',
           '-I'+str(src), '-I'+str(root/'third_party/m110-modem/src'),
           *map(str,sorted(src.glob('*.cpp'))), str(harness), '-o', str(out/'paired')]
    if compile_now: subprocess.run(cmd,check=True)

def run(out, cells, arms=('baseline','dense'), trials=12, edge=None, channel=None):
    for arm in arms:
        env = dict(os.environ, SINDRI_EOM_TRACE='1')
        for v in ('SINDRI_DENSE','SINDRI_REPAIR','SINDRI_EDGE','SINDRI_CHANNEL'): env.pop(v,None)
        env['SINDRI_TRIALS']=str(trials)
        if edge: env['SINDRI_EDGE']=edge
        if channel: env['SINDRI_CHANNEL']=channel
        if arm == 'dense': env['SINDRI_DENSE']='1'
        if arm == 'repair': env['SINDRI_REPAIR']='1'
        for family,snr,seed in cells:
            with (out/f'{arm}-{seed}.jsonl').open('w') as f, (out/f'{arm}-{seed}.trace').open('w') as t:
                subprocess.run([out/'paired',str(snr),str(seed),family],env=env,stdout=f,stderr=t,check=True)

def load_rows(out, name, seed, trials=12):
    rows=[json.loads(l) for l in (out/f'{name}-{seed}.jsonl').read_text().splitlines()]
    result={(r['test'],r['seed'],r['arm']):r for r in rows}
    assert len(result)==len(rows)==6*trials
    return result

def accepted(r, prefix): return r[prefix+'_clean'] and r[prefix+'_exact']
def wrong(r, prefix): return r[prefix+'_clean'] and not r[prefix+'_exact']

def summary(out,cells,candidate='dense',trials=12):
    for family,snr,seed in cells:
        a,b=[load_rows(out,x,seed,trials) for x in ('baseline',candidate)]
        assert a.keys()==b.keys()
        for policy in (-1,0,1):
            keys=[k for k in a if k[2]==policy]
            stats={}
            for p in ('first','second'):
                stats[p]=dict(baseline=sum(bool(accepted(a[k],p)) for k in keys),
                              candidate=sum(bool(accepted(b[k],p)) for k in keys),
                              losses=[list(k[:2]) for k in keys if accepted(a[k],p) and not accepted(b[k],p)],
                              gains=[list(k[:2]) for k in keys if not accepted(a[k],p) and accepted(b[k],p)],
                              wrong_before=sum(bool(wrong(a[k],p)) for k in keys),
                              wrong_after=sum(bool(wrong(b[k],p)) for k in keys),
                              new_wrong=[list(k[:2]) for k in keys if not wrong(a[k],p) and wrong(b[k],p)],
                              exact_loss=[list(k[:2]) for k in keys if a[k][p+'_exact'] and not b[k][p+'_exact']])
            print(json.dumps(dict(candidate=candidate,family=family,snr=snr,policy=policy,**stats,
                extra_clean=sum(b[k]['extra_clean'] for k in keys),
                reports=[sum(r[k]['burst_count'] for k in keys) for r in (a,b)],
                median_added_cpu_ms=round(statistics.median(b[k]['decode_cpu_ms']-a[k]['decode_cpu_ms'] for k in keys),3))),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--phase',choices=['primary','controls','repair','fresh','edges','awgn','summary'],default='primary')
    args=p.parse_args()
    out=args.out.resolve()
    if args.phase=='primary':
        out.mkdir(parents=True,exist_ok=False)
        build(args.root.resolve(),out)
        run(out,PRIMARY)
        summary(out,PRIMARY)
    elif args.phase=='repair':
        if not (out/'paired').exists():
            out.mkdir(parents=True,exist_ok=True)
            build(args.root.resolve(),out)
        run(out,PRIMARY,('repair',))
        summary(out,PRIMARY,'repair')
    elif args.phase=='controls':
        run(out,CONTROLS,('baseline','repair'))
        summary(out,CONTROLS,'repair')
    elif args.phase=='fresh':
        cells=[('3200',s,5550001+100*i) for i,s in enumerate((24,27,30))]+[
            ('6400',30,5550301),('decoy',24,5550401)]
        run(out,cells,('baseline','repair'),trials=4)
        summary(out,cells,'repair',trials=4)
    elif args.phase in ('edges','awgn'):
        if not (out/'paired').exists():
            out.mkdir(parents=True,exist_ok=True)
            build(args.root.resolve(),out)
        for i, edge in enumerate(('quiet64','quietblock','boundary','shortfill')):
            cells=[('3200',36,(5551501 if args.phase=='awgn' else 5551001)+100*i)]
            print('EDGE',edge,flush=True)
            run(out,cells,('baseline','repair'),trials=2,edge=edge,channel='awgn' if args.phase=='awgn' else None)
            summary(out,cells,'repair',trials=2)
    else:
        summary(out,PRIMARY)

if __name__=='__main__': main()
