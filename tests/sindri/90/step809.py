"""Cross block-local input level with a feedforward-only LMS step change."""
from pathlib import Path
import sys

from gain806 import EXTRA, FRESH, require, snap
from extent659 import replace_once


def prepare(src):
    path = src/'third_party/m110-modem/src/equalizer/frame_dfe.h'
    code = replace_once(path.read_text(), '    int frames() const { return frame_; }', '''
    float multiplier809 = 1.f;
    int frames() const { return frame_; }''')
    anchor = '            // Get current frame data and probes'
    path.write_text(replace_once(code,anchor,'''
            if (multiplier809!=1.f && (frame_==252 || frame_==288)) {
                const auto base809 = config(false,true);
                dfe_.set_step(base809.mu_ff * (frame_==252 ? multiplier809 : 1.f),
                              base809.mu_fb);
            }
'''+anchor))


# Include compensating step and its reciprocal. Also test the lower
# step alone. Keep the two 806 reference paths for parity checks.
TRACE = replace_once(EXTRA,'for (float factor : {0.5f,1.f,2.f}) {','''
            if (S.cfg.use_nlms || tracking_dfe_step(S.mcfg)!=4) std::abort();
            const float levels809[] = {1,2,2,1,1};
            const float steps809[] = {1,1,.25f,.25f,4};
            for (int j809=0;j809<5;++j809) {
                float factor = levels809[j809];''')
TRACE = replace_once(TRACE,'FrameDfeOutput eq806;', '''
                copy806.multiplier809 = steps809[j809];
                FrameDfeOutput eq806;''')
TRACE = replace_once(TRACE,'factor==1','j809==0')
TRACE = replace_once(TRACE,'int(2*factor)','j809')


def inspect(row,data,lines):
    variants = [list(map(int,l.split()[2:])) for l in lines if l.startswith('T663 gain ')]
    require([v[0] for v in variants]==list(range(5)) and all(len(v)==181 for v in variants),'arms')
    blocks = snap.inspect(row,data,[l for l in lines if not l.startswith('T663 gain ')])
    blocks[7]['arms809'] = [v[1:] for v in variants]
    return blocks


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=FRESH,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   extra=[('        stream_feed_soft(soft);',TRACE)],channel=snap.channel,
                   prepare=prepare)
