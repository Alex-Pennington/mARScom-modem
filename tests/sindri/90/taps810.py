"""Exact LMS change of units and initial-tap ablation at a 150S boundary."""
from pathlib import Path
import sys

from extent659 import replace_once
from gain806 import snap, require

CASES = [(f'noise/150S/hold810-{kind}',s)
         for s in range(8100101,8100105) for kind in ('noise','pure')]


def prepare(src):
    folder = src/'third_party/m110-modem/src/equalizer'
    path = folder/'dfe.h'
    anchor = '    int symbol_count() const { return symbol_count_; }'
    path.write_text(replace_once(path.read_text(),anchor,anchor+'''
    void change810(float units, float initial) {
        if (config_.use_nlms || config_.lookahead!=5 || config_.ff_taps!=11)
            std::abort();
        for (auto& v:ff_delay_) v *= units;
        for (auto& v:ff_taps_) v *= initial/units;
        config_.mu_ff /= units*units;
    }
'''))
    path = folder/'frame_dfe.h'
    anchor = '    int frames() const { return frame_; }'
    path.write_text(replace_once(path.read_text(),anchor,anchor+'''
    void change810(float units, float initial) {
        if (frame_!=252 || data_step_!=4 || AHEAD!=5) std::abort();
        dfe_.change810(units,initial);
    }
'''))


TRACE = r"""
        if (S.blocks_fed==7) {
            if (f0!=252 || f1!=288 || !S.dfe || S.data_base || S.eof || S.cfg.use_nlms)
                std::abort();
            FrameDfe prefix(S.u,S.k,S.bf,S.br.preamble_symbols,false,
                            S.pre_data,std::numeric_limits<int>::max(),tracking_dfe_step(S.mcfg));
            FrameDfeOutput eq0;
            const size_t cut = f0*S.p+5;
            auto partial = S.pcv();
            partial.resize(cut);
            prefix.advance(partial,false,eq0);
            if (prefix.frames()!=252 || eq0.symbols.size()!=cut-5) std::abort();
            FrameDfeOutput changed;
            for (int arm=0;arm<4;++arm) {
                auto copy = prefix;
                auto eq = eq0;
                auto input = S.pcv();
                const float units = (arm==1 || arm==2) ? 2.f : 1.f;
                copy.change810(units,arm>=2 ? 2.f : 1.f);
                for (size_t i=cut;i<input.size();++i) input[i]*=units;
                copy.advance(input,false,eq);
                if (eq.symbols.size()!=E.size() || copy.frames()<288) std::abort();
                std::vector<soft_bit_t> alt;
                S.codec->demap_frames(eq.symbols,f0,f1,S.phase_offset,opts,alt);
                if (arm<2 && (eq.symbols!=E || alt!=soft)) std::abort();
                if (arm==2) changed=eq;
                if (arm==3 && (eq.symbols!=changed.symbols || eq.symbols==E)) std::abort();
                std::fprintf(stderr,"T663 taps %d",arm);
                for (auto x:S.codec->block_viterbi_input(alt)) std::fprintf(stderr," %d",int(x));
                std::fprintf(stderr,"\n");
            }
        }
"""


def inspect(row,data,lines):
    tag = 'T663 taps '
    arms = [list(map(int,l.split()[2:])) for l in lines if l.startswith(tag)]
    require([v[0] for v in arms]==list(range(4)) and all(len(v)==181 for v in arms),'arms')
    blocks = snap.inspect(row,data,[l for l in lines if not l.startswith(tag)])
    blocks[7]['taps810'] = [v[1:] for v in arms]
    return blocks


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   extra=[('        stream_feed_soft(soft);',TRACE)],channel=snap.channel,
                   prepare=prepare)
