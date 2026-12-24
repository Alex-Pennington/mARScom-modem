# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed EOM 360. Compare stock, own gain, all single omissions,
then two-timing LS stability (primary). Reject any exact loss, new
wrong, block deterioration or null delivery. Require disjoint gain.
Select by phase-aligned simulated channel before generating any bursts."""
import subprocess
import numpy as np
import gate516
from own519 import decide, terms, reductions
from pair518 import evidence, deletion

source = r"""
#include <algorithm>
#include <complex>
#include <iostream>
#include <vector>
#include "channel/appe_channel.h"

using Complex = std::complex<double>;

std::vector<Complex> profile(int seed) {
    appe::Rng rng(seed,100);
    auto gains = appe::fading_gains(61000,9600,.5,0,rng);
    std::vector<Complex> out;
    for (int pos=-68; pos<360; ++pos)
        out.push_back(gains.at(8832+128*pos+64));
    return out;
}

int main() {
    int reference[] = {5181023,5151157,5181429};
    int first[] = {240,240,320}, end[] = {280,320,360};
    for (int group=0; group<3; ++group) {
        auto ref = profile(reference[group]);
        std::vector<std::pair<double,int>> order;
        int start = 5191001+160*group;
        for (int seed=start; seed<start+160; ++seed) {
            auto test = profile(seed);
            Complex cross{};
            double power = 0;
            for (int k=0; k<int(test.size()); ++k) {
                int pos = k-68;
                double weight = pos>=first[group] && pos<end[group] ? 1. : .025;
                cross += weight*std::conj(test[k])*ref[k];
                power += weight*(std::norm(test[k])+std::norm(ref[k]));
            }
            order.emplace_back(power-2*std::abs(cross),seed);
        }
        std::sort(order.begin(),order.end());
        for (int j=0; j<2; ++j) std::cout << order[j].second << "\n";
    }
}
"""


def select(view, adjacent, native):
    winner, bit, gaps = decide(view, adjacent, native)
    if winner is None:
        return None, bit
    bits, _, corr, used = native
    stock = gate516.digits(bits)[1]
    proposal = view.d[winner]
    rows = terms(corr, used, stock, proposal)
    full, omit = reductions(rows[-1])
    prior = (min(gaps) > 0 and evidence(corr, used, stock, proposal)[1].sum() > 0
             and deletion(corr, used, stock, proposal).min() > 0)
    print('own, minima, LS, prior', full, omit.min(1).tolist(), gaps, bool(prior), flush=True)
    if full <= 0:
        return None, 'own veto'
    if np.min(omit) <= 0:
        label = 'base veto'
    else:
        label = 'accept' if min(gaps) > 0 else 'LS veto'
    return gate516.unpack(proposal), label


def jobs():
    binary = gate516.root/'profile519'
    path = binary.with_suffix('.cpp')
    path.write_text(source)
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(path),'-o',str(binary)],check=True)
    fades = list(map(int,subprocess.check_output([binary],text=True).split()))
    payloads = [s for s in range(5192001,5193001) if len(gate516.fixture(s))==90][:6]
    assert len(set(fades)) == len(payloads) == 6
    for j, fade in enumerate(fades):
        signal = (payloads[j],fade,5193001+j,(-1,0,3,4,2,3)[j])
        for mode in ('single','null'):
            yield signal,mode


if __name__ == '__main__':
    gate516.select = select
    for signal,mode in jobs():
        gate516.test(signal,mode)
