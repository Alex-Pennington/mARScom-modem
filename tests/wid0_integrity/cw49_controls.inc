// SPDX-License-Identifier: GPL-3.0-or-later
// Genuine single-frame and three-frame controls. Use the public transmitter.
#include "m110d/appd_tx.h"
#include <random>

static std::vector<double> cw49_audio(int seed, const std::string& mode, std::string& truth) {
    std::mt19937 gen(seed);
    std::vector<uint8_t> msg(15);
    for (auto& x : msg) x = gen() & 255;
    truth.assign(msg.begin(), msg.end());
    TxConfig c;
    c.wid = mode.at(0) == 'l' ? 0 : 1;
    c.interleaver = c.wid ? 1 : 3;
    c.tlc_blocks = 0;
    auto render = [&](bool single) {
        c.single_fixed = single;
        c.superframes = single ? 1 : 3;
        std::string error;
        if (!tx_check(c, error)) std::abort();
        auto audio = tx_modulate(tx_symbols(c, msg), 9600, 0.9);
        audio.insert(audio.begin(), 1920, 0.);
        audio.resize(audio.size()+1920);
        return audio;
    };
    auto single = render(true);
    double power = 0.;
    for (double x : single) power += x*x;
    power /= single.size();
    std::normal_distribution<double> noise(0, std::sqrt(power*std::pow(10., -.8)));
    auto v = mode.substr(1) == "single" ? single : render(false);
    if (mode.substr(1) == "cut") v.resize(4444);
    for (auto& x : v) x += noise(gen);
    return v;
}
