"""Move a single feedforward tap change around the 150S impairment."""
from pathlib import Path
import sys

import taps810 as prior
from taps810 import replace_once, require, snap, CASES

OFFSETS = (-36,-6,-1,0,1,6,18,35)


def prepare(src):
    prior.prepare(src)
    p = src/'third_party/m110-modem/src/equalizer/frame_dfe.h'
    s = replace_once(p.read_text(),'    void change810(','''    int onset811 = -1;
    void change810(''')
    anchor = '            // Get current frame data and probes'
    p.write_text(replace_once(s,anchor,'''
            if (frame_==onset811) dfe_.change810(1.f,2.f);
'''+anchor))


STATE = '''
        std::vector<FrameDfe> shadow811;
        std::vector<FrameDfeOutput> out811;
'''
ADVANCE = '''
            if (S.dfe) {
                if (S.shadow811.empty()) {
                    if (S.cfg.use_nlms || S.dfe->frames()!=0 || tracking_dfe_step(S.mcfg)!=4)
                        std::abort();
                    for (int at : {-1,STARTS}) {
                        S.shadow811.push_back(*S.dfe);
                        S.shadow811.back().onset811=at;
                        S.out811.emplace_back();
                    }
                }
                for (size_t j=0;j<S.shadow811.size();++j)
                    S.shadow811[j].advance(S.pcv(),S.eof,S.out811[j]);
            }
'''.replace('STARTS',','.join(str(252+i) for i in OFFSETS))
TRACE = r"""
        if (S.out811.size()!=9 || S.out811[0].symbols!=E || S.bf!=36) std::abort();
        for (size_t j=0;j<S.out811.size();++j) {
            const auto& symbols=S.out811[j].symbols;
            if (symbols.size()!=E.size()) std::abort();
            if (!S.cfg.use_snr_weighted_demapper || !S.cfg.estimate_snr_from_probes)
                std::abort();
            auto config=opts;
            const float db=S.codec->estimate_snr_from_probes(
                std::vector<complex_t>(symbols.begin(),symbols.begin()+f1*S.p));
            config=DecodeOptions::snr_weighted(db);
            std::vector<soft_bit_t> fixed;
            S.codec->demap_frames(symbols,f0,f1,S.phase_offset,opts,fixed);
            fixed.resize(S.codec->block_size(),0);
            std::vector<soft_bit_t> alt;
            S.codec->demap_frames(symbols,f0,f1,S.phase_offset,config,alt);
            if (j==0 && alt!=soft) std::abort();
            alt.resize(S.codec->block_size(),0);
            std::fprintf(stderr,"T663 onset %zu %zu %.9g",S.blocks_fed,j,double(db));
            for (auto x:S.codec->block_viterbi_input(fixed)) std::fprintf(stderr," %d",int(x));
            for (auto x:S.codec->block_viterbi_input(alt)) std::fprintf(stderr," %d",int(x));
            std::fprintf(stderr,"\n");
        }
"""
EXTRA = [('        const std::vector<complex_t>& pcv() const',STATE),
         ('            if (S.dfe) S.dfe->advance(S.pcv(), S.eof, S.eq);',ADVANCE),
         ('        stream_feed_soft(soft);',TRACE)]


def inspect(row,data,lines,count=9):
    tag = 'T663 onset '
    rows = [l.split()[2:] for l in lines if l.startswith(tag)]
    require([list(map(int,r[:2])) for r in rows]==[[i,j] for i in range(24) for j in range(count)]
            and all(len(r)==363 for r in rows),'24 coded blocks')
    b = snap.inspect(row,data,[l for l in lines if not l.startswith(tag)])
    for label,start in [('fixed811',3),('onset811',183)]:
        b[7][label] = [[int(v) for r in rows[j::count] for v in r[start:start+180]] for j in range(count)]
    b[7]['db811'] = [[float(r[2]) for r in rows[j::count]] for j in range(count)]
    b[7]['truth811'] = [(v>>k)&1 for v in data for k in range(8)]
    return b


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   extra=EXTRA,channel=snap.channel,prepare=prepare)
