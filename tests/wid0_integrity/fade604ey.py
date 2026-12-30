# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate filtered signal and additive noise in the 604er windows."""
from partition604er import NOISE, Path, sys, np, build, run, errors, TemporaryDirectory

TRACE = NOISE[:NOISE.index('        for(long i=')] + r"""
        auto signal = y;
        run_biquads(audio_filter(c, fs), signal);
        std::vector<double> noise(y.size()), draws(y.size());
        for(long i=0;i<long(y.size());++i){
            const bool target=(i>=start(2) && i<start(3)) || (i>=start(6) && i<start(7));
            const bool sham=i>=start(4) && i<start(5);
            double scale=sd;
            if ((mask604==4 && !target) || (mask604==8 && sham)) scale=high;
            if (mask604==9 && target) scale=std::sqrt(st.span.power*(fs/2.0)/c.noise_bw_hz);
            draws[i]=original.normal();
            noise[i]=scale*draws[i];
            y[i]+=noise[i];
        }
        run_biquads(audio_filter(c, fs), noise);
        for(auto p:{&signal,&noise,&draws})
            std::fwrite(p->data(),sizeof(double),p->size(),stderr);
"""


def power(x, bounds):
    return np.array([10*np.log10(np.mean(x[i:j]**2)) for i,j in zip(bounds,bounds[1:])])


def compare(a, b):
    return [(int(a[i:i+10],16)^int(b[i:i+10],16)).bit_count()
            for i in range(0,len(a),10)]


def report():
    t = [4803416, -5, 75, 20, .5, 6, 450, 2550, 'dual']
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'probe', TRACE)
        for mask in (0, 4, 8, 9):
            (ref, arms, raw), trace = run(d, d/'probe', t, 10*mask+1)
            header, data = trace.split(b'\n', 1)
            payload, n = map(int, header.split())
            assert (payload,n)==(8832,61953)
            signal, noise, draws = np.frombuffer(data, dtype=np.float64).reshape(3,n)
            np.testing.assert_allclose(np.frombuffer(raw, dtype=np.float64),
                                       signal+noise, rtol=0, atol=1e-11)
            bounds = np.floor((payload+5120*np.arange(10))*1.00002+.5).astype(int)
            if mask == 0:
                original = signal, draws, ref, arms
                print('signal dB',power(signal,bounds).round(3))
                print('noise dB',power(noise,bounds).round(3))
            np.testing.assert_array_equal(signal, original[0])
            np.testing.assert_array_equal(draws, original[1])
            assert ref==original[2]
            print(mask, 'S/N dB', (power(signal,bounds)-power(noise,bounds)).round(3))
            for k,a in enumerate(arms):
                e = errors(ref,a)
                print(k,a[:5],e,'delta',compare(a[-1],original[3][k][-1]) if e else None,flush=True)
                if mask in (0,4):
                    assert a[:5]==[1,1,1,360,10]
                    assert e==[0,0,20 if mask else (22,17)[k],0,0,0,(26,22)[k],0,0]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
