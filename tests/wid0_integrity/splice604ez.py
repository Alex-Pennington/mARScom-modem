# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold the post-filter suffix byte-identical. No receiver change."""
from unittest.mock import patch
import kit604ab as kit
from history604ez import Path, np, run, errors, compare, TemporaryDirectory

EDIT = r"""
        Rng original(c.seed, 1);
        auto low = y;
        const double high=std::sqrt(st.span.power/std::pow(10.0,0.8)*(fs/2.0)/c.noise_bw_hz);
        auto start = [&](long b) {
            return std::lround((payload604+b*5120)*(1.0+c.ppm*1e-6));
        };
        long begin=mask604==2 ? start(0) : 0;
        long end=mask604==1 ? start(0) : start(2)-512;
        for(long i=0;i<long(y.size());++i){
            auto draw=original.normal();
            low[i]+=sd*draw;
            y[i]+=(i>=begin && i<end ? high : sd)*draw;
        }
        run_biquads(audio_filter(c, fs), low);
        run_biquads(audio_filter(c, fs), y);
        std::copy(low.begin()+start(2),low.end(),y.begin()+start(2));
        std::fwrite(low.data(),sizeof(double),low.size(),stderr);
        return y;
"""


def report():
    replace = kit.replace

    def inject(f, k, v):
        replace(f, k, EDIT if 'redraw(c.seed, 60410)' in v else v)

    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        with patch.object(kit,'replace',inject):
            kit.build(d/'probe')
        original = None
        for mask in (3,1,2):
            t = [4803416, -5, 75, 20, .5, 6, 450, 2550, 'dual']
            (ref,arms,wave),low = run(d,d/'probe',t,10*mask+1)
            if original is None:
                original = low, ref, arms
            assert original[:2]==(low,ref) and len(low)==len(wave)==61953*8
            assert wave[19072*8:]==low[19072*8:] and wave!=low
            if mask==2:
                assert wave[:8832*8]==low[:8832*8]
            for k,a in enumerate(arms):
                assert a[:5]==[1,1,1,360,10]
                print(mask,k,errors(ref,a),compare(a[-1],original[2][k][-1]),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
