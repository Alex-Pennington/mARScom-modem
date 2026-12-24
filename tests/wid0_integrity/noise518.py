# SPDX-License-Identifier: GPL-3.0-or-later
"""Noise-only lock transfer. Build against the private native516 overlay.
Use stream 1. Never feed noise or oracle values into a live decoder."""
from pathlib import Path
import subprocess
import numpy as np
from cross516 import base, sample, last, other
from predict517 import capture
from cross513 import grid, first, original, fit, apply, corr, rms

root = Path('noise518')
source = r"""
int main(int argc, char **argv){
    appe::Config cfg;
    cfg.bp_lo_hz=300;
    cfg.bp_hi_hz=2700;
    for(int j=1;j<argc;++j){
        std::vector<double> noise(64000);
        if(std::string(argv[j])=="impulse") noise[9600]=1;
        else {
            appe::Rng rng(std::stoull(argv[j]),1);
            for(auto &x:noise)x=rng.normal();
        }
        appe::run_biquads(appe::audio_filter(cfg,9600),noise);
        auto y=to_baseband(noise,9600,4);
        if(std::fwrite(y.data(),sizeof(cplx),y.size(),stdout)!=y.size())return 1;
    }
    return 0;
}
"""


def build():
    root.mkdir(mode=0o700, exist_ok=True)
    prefix = Path('native516/bench.cpp').read_text().split('namespace {', 1)[0]
    (root/'noise.cpp').write_text(prefix+source)
    subprocess.run(['g++', '-O2', '-std=c++17', '-pthread', '-Inative516',
                    '-DM110D_WALSH_FING_THR=2.0', str(root/'noise.cpp'),
                    '-o', str(root/'noise')], check=True)


def generate(seeds):
    raw = subprocess.check_output([root/'noise', *map(str, seeds)])
    return np.frombuffer(raw, 'c16').reshape(len(seeds), 64000)


def recover(noise, observed, start):
    # Recover the effective interpolation and carrier of synthetic grids
    # missing explicit telemetry. Verify every complex sample afterwards.
    k = 2*np.arange(len(observed))
    target = abs(observed)**2
    trials = []
    for n in range(int(start)-12, int(start)+13):
        a, b = noise[n+k], noise[n+k+1]
        X = np.stack([abs(a)**2, 2*(a.conj()*b).real, abs(b)**2], axis=1)
        beta = np.linalg.lstsq(X, target, rcond=None)[0]
        parts = np.sqrt(np.maximum(beta[[0, 2]], 0))
        if parts.sum():
            trials.append((np.linalg.norm(X@beta-target), n+parts[1]/parts.sum(), parts.sum()))
    _, pos, scale = min(trials)
    times = pos+k
    unrotated = sample(noise, 0, times)
    angle = np.unwrap(np.angle(observed*unrotated.conj()))
    freq = -np.polyfit(times, angle, 1)[0]*9600/(2*np.pi)
    error = np.max(abs(scale*sample(noise, freq, times)-observed))
    assert error < 1e-8, (pos, freq, error)
    return pos, freq


def lock(t, i, z, adj):
    pos = adj[1][0]
    times = pos+2*np.arange(z.count)
    if t in (last, other):
        f, noisy, clean = base(t)
        for x, obs in zip((noisy, clean), z.y[[1, 3]]):
            assert np.max(abs(sample(x, f, times)-obs)) < 1e-10
        return pos, f
    result = recover(generate([t[2]])[0], z.y[1]-z.y[3], pos)
    assert abs(result[0]-pos) < 1e-7
    return pos, result[1]


def at(noise, position, frequency):
    times = position+2*np.arange(2496)
    return np.stack([sample(x, frequency, times) for x in noise])


def rawcov(x):
    return corr(x)*np.mean(abs(x)**2)


def audit(noise, reference, target):
    start, f = target
    n = np.floor(start)
    # The two hybrid fits use the identical input slice as the target.
    settings = [reference, (n+reference[0]%1, reference[1]),
                (n+reference[0]%1, f), (start, reference[1]), target]
    test = at(noise[8:], *target)
    actual = rawcov(test)
    print('lock', start, f, 'held power', actual[0].real, 'rms', rms(test))
    for position, frequency in settings:
        train = at(noise[:8], position, frequency)
        rel = np.linalg.norm(rawcov(train)-actual)/np.linalg.norm(actual)
        err = np.sqrt(np.mean(abs(corr(train)[1:]-corr(test)[1:])**2))
        print(round(position, 6), round(frequency, 6), 'relative covariance, lag error, RMS',
              np.round([rel, err, rms(apply(test, fit(train)))], 7).tolist(), flush=True)


if __name__ == '__main__':
    build()
    reference = recover(generate([5120001])[0], original(grid(first))[0], 8832+4*5120+34)
    noise = generate(range(5180001, 5180017))
    for key in (last, other):
        z, adj = capture(key, 7)
        audit(noise, reference, lock(key, 7, z, adj))
