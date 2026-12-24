# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic pairwise diagnostic only. Compare fixed-channel counterfactuals.
Keep the original amplitude scale, noise, reference neighbors and channel draws.
This deliberately uses transmitter and simulator knowledge unavailable at RX."""
from hashlib import sha256
from blind528 import (np, work, baseline, Path, audit525, read, passes, projected_list,
                      profile, unpack, bits, subprocess, shutil, change, os)
from payload_audit import fixture
from scipy.signal import butter, sosfilt, welch

dest = Path('oracle528')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d','channel'):
        shutil.copytree(baseline/folder,dest/folder)
    ch = dest/'channel/appe_channel.h'
    code = change(ch.read_text(),'    st.noise_var = 0;', '    clean528=y;\n    st.noise_var = 0;')
    code = change(code,'    run_biquads(audio_filter(c, fs), y);',
                  '    noisy528=y;\n    run_biquads(audio_filter(c, fs), y);')
    ch.write_text(code)
    src = '#include <vector>\ninline std::vector<double> clean528,noisy528;\ninline double peak528=0;\n'
    src += (baseline/'bench.cpp').read_text()
    src = change(src,'    for (auto& value : audio) value *= 0.9 / peak;',r'''
    if(!peak528)peak528=peak;
    for(auto& value:audio)value*=0.9/peak528;''')
    src = src[:src.index('    if(mode=="null"){')] + r'''
    auto s=clean528, y=noisy528;
    const double variance=stats.noise_var;
    const int start=40*std::stoi(argv[13]);
    if(start+40>8*int(payload.size()))std::abort();
    auto dump=[](const auto& row){
        if(std::fwrite(row.data(),sizeof(double),row.size(),stdout)!=row.size())std::abort();
    };
    auto rival=payload;
    auto word=std::stoull(argv[14]);
    for(int j=0;j<40;j++){
        int k=start+j;
        unsigned mask=128u>>(k%8);
        if((word>>((j+34)%40))&1u)rival[k/8]|=mask;
        else rival[k/8]&=~mask;
    }
    cfg.snr_db=std::numeric_limits<double>::infinity();
    auto other=appe::apply(burst(rival,0),kSampleRate,cfg,stats);
    auto filtered=s;
    appe::run_biquads(appe::audio_filter(cfg,kSampleRate),filtered);
    std::printf("%.17g\n",variance);
    dump(s);dump(y);dump(clean528);dump(filtered);dump(audio);dump(other);
}
'''
    (dest/'bench.cpp').write_text(src)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}','-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp','-o',dest/'probe'],check=True)


def weighted(pair):
    # Compare the simulator response with an estimate based on lead audio.
    # All templates still have oracle gain, timing, channel and neighbors.
    s, y, r = pair[1]
    cascade = np.vstack([butter(8, edge, typ, fs=9600, output='sos')
                         for edge,typ in [(450,'highpass'),(2550,'lowpass')]])
    np.testing.assert_allclose(sosfilt(cascade, pair[0], axis=1), pair[1], atol=1e-11, rtol=0)
    n = len(s)
    response = np.fft.rfft(sosfilt(cascade,np.r_[1.,np.zeros(n-1)]))
    freq, power = welch(y[256:1536],fs=9600,nperseg=256,noverlap=128,detrend=False)
    fit = np.interp(np.fft.rfftfreq(n,1/9600),freq,power)
    # Score the difference of residual energies, normalized by weighted
    # clean separation. Count paired positive and negative frequencies.
    d = np.fft.rfft(s-r)
    e = np.fft.rfft(y-s)
    mult = np.full(len(d),2.)
    mult[0] = 1.
    if n%2 == 0:
        mult[-1] = 1.
    def margin(weight):
        return 1 + 2*np.sum(weight*mult*(d.conj()*e).real)/np.sum(weight*mult*abs(d)**2)
    raw = np.vdot(s-r,y-s)/np.vdot(s-r,s-r)
    np.testing.assert_allclose(margin(1.),1+2*raw,atol=1e-10,rtol=0)
    for name, psd in [('known',abs(response)**2),('lead',fit)]:
        print(name, 'normalized margins at loads .1 .01 .001',
              np.round([margin(1/(psd+eps*psd.max())) for eps in [.1,.01,.001]],5))


def inspect(channel, seed, noise, block, prefix):
    audit525.root = work
    z = read(seed,block)
    truth = int(np.roll(unpack(fixture(seed)).astype(int)[40*block:40*block+40],-6)
                @ (1<<np.arange(40)))
    candidates = np.unique(np.r_[*passes(z),projected_list(z)[0]])
    scores = profile(z,candidates,z.y[1:2])[0]
    rival = next(int(candidates[j]) for j in np.argsort(-scores) if candidates[j]!=truth)
    for name, word in [('stock',z.initial),('rival',rival)]:
        assert word!=truth
        args = [dest/'probe',channel,'short',-3,75,20,1,0,450,2550,'single','0',1,block,word]
        data = subprocess.check_output(list(map(str,args)),env=dict(os.environ,
                PAYLOAD524=str(seed),NOISE526=str(noise)))
        label, variance, raw = data.split(b'\n',2)
        np.testing.assert_array_equal(unpack(label.decode())[40*block:40*block+40],bits(truth))
        pair = np.frombuffer(raw,dtype=np.float64).reshape(2,3,-1)
        assert sha256(pair[1,1].tobytes()).hexdigest().startswith(prefix)
        print(seed, name, 'bits', (word^truth).bit_count())
        for stage, (s,y,r) in zip(['white','filtered'],pair):
            delta = s-r
            disturbance = y-s
            distance = np.vdot(delta,delta)
            cross = 2*np.vdot(delta,disturbance)
            gain = distance+cross
            np.testing.assert_allclose(gain,np.linalg.norm(y-r)**2-np.linalg.norm(y-s)**2,
                                       rtol=1e-9,atol=1e-9)
            print(stage, 'distance cross net in units of clean separation',
                  np.round([1,cross/distance,gain/distance],5),
                  'log likelihood ratio' if stage=='white' else 'unweighted only',
                  round(float(gain/(2*float(variance))),5) if stage=='white' else '')
        weighted(pair)


if __name__ == '__main__':
    if not (dest/'probe').exists():
        build()
    inspect(5281052,5281203,5281303,6,'0c78d47e8080f43b')
    inspect(5270801,5280102,5271003,7,'34d8a22c4c6c47d7')
