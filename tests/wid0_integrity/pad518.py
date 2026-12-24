# SPDX-License-Identifier: GPL-3.0-or-later
"""Check pulse support before and after passband filtering and shifting.
Use identical path identities and timing. Clean data for diagnostics only."""
from functools import lru_cache
from noise518 import root, Path, subprocess, np, lock, apply
from cov518 import whitener
from predict517 import capture, inputs, offsets, shift, modes, words, rank
from factor518 import targets, controls
from response512 import basis, response

source = r"""
int main(){
    const auto taps=srrc_taps(4,8,kRolloff);
    if(taps.size()!=65 || std::fwrite(taps.data(),8,65,stdout)!=65)return 1;
    for(int i=0;i<40;++i)for(int d=0;d<4;++d)for(int j=0;j<32;++j){
        cplx chip=psk8(walsh_scrambler()[(32*i+j)%kWalshScrLen]+walsh_chip(d,i==39,j));
        if(std::fwrite(&chip,sizeof(chip),1,stdout)!=1)return 1;
    }
    return 0;
}
"""


def build():
    prefix = Path('native516/bench.cpp').read_text().split('namespace {', 1)[0]
    (root/'pulse.cpp').write_text(prefix+source)
    subprocess.run(['g++', '-O2', '-std=c++17', '-pthread', '-Inative516',
                    '-DM110D_WALSH_FING_THR=2.0', str(root/'pulse.cpp'),
                    '-o', str(root/'pulse')], check=True)


@lru_cache(maxsize=1)
def pulses():
    data = subprocess.check_output([root/'pulse'])
    taps = np.frombuffer(data, 'f8', 65)
    chips = np.frombuffer(data, 'c16', offset=65*8).reshape(160, 32)
    pulse = np.convolve(taps, taps)[::2]
    bank = np.zeros((160, 4096), complex)
    for i, row in enumerate(chips):
        for j, chip in enumerate(row):
            start = 64*(i//4)+2*j
            bank[i, start:start+len(pulse)] += pulse*chip
    return bank


def extended(v):
    bank = pulses()
    window = slice(32+v.skip, 32+v.skip+v.count)
    assert np.max(abs(bank[:, window]-basis(v))) < 1e-12
    f = np.fft.fftfreq(4096, 1/4800.)
    delay = -np.angle(response(.5)/response(-.5))/(2*np.pi)
    H = response(f)/response(0.)*np.exp(2j*np.pi*f*delay)
    H[f+1725 <= 0] = 0
    B = np.fft.fft(bank)*H
    return lambda k: np.fft.ifft(B*np.exp(2j*np.pi*f*k/9600))[:, window]


def diagnostic(t, i):
    z, adj = capture(t, i)
    v = inputs(z)
    target = lock(t, i, z, adj)
    W = whitener(target, 12, 0.)
    bank, wide = shift(v), extended(v)
    phi = modes(v)
    edge = np.minimum(np.arange(v.count), np.arange(v.count)[::-1]) < 32
    for k in offsets(v, adj, bank)[1:]:
        narrow = bank(k)
        order = np.argsort(-rank(v, narrow, lambda x: x)[0])[:16]
        data = []
        for A in [narrow, wide(k)]:
            X = (words(z)[np.r_[order, z.N]] @ A)[:, None, :]*phi
            for weighted in (False, True):
                D = (apply(X, W) if weighted else X).transpose(0, 2, 1)
                y, clean = apply(z.y[[1, 3]], W) if weighted else z.y[[1, 3]]
                H = D.conj().transpose(0, 2, 1)
                gains = np.linalg.solve(H @ D, H @ np.stack([y, clean], axis=1))
                residual = np.stack([y, clean], axis=1) - D @ gains
                costs = (abs(residual)**2).sum(1)
                winner = order[costs[:-1, 0].argmin()]
                errors = abs(residual[-1, :, 1])**2
                data.append([round(float(errors.sum()/np.vdot(clean, clean).real), 6),
                             round(float(errors[edge].sum()/errors.sum()), 4),
                             int(z.errors[winner])])
        print(t[0], t[2], i, round(float(k), 5), data, flush=True)


if __name__ == '__main__':
    build()
    for t, i in targets+controls[:1]:
        diagnostic(t, i)
