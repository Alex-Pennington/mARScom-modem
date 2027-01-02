// SPDX-License-Identifier: GPL-3.0-or-later
// Emit a fixed linear encoder basis and pulse shapes. No audio input.
#include "m110d/appd_tx.h"
#include <cstdio>
using namespace m110d;

int main() {
    if (walsh_selftest() || sizeof(double) != 8) return 1;
    const auto& ip = *interleaver_params(0, 1);
    const auto& wp = *waveform_params(0);
    if (ip.input_bits != 40 || ip.bits != 80) return 2;
    unsigned char basis[40][40]{};
    for (int i = 0; i < 40; ++i) {
        int bits[40]{};
        bits[39-i] = 1;
        auto coded = tx_encode_block(bits, wp, ip);
        if (coded.size() != 80) return 3;
        for (int j = 0; j < 40; ++j)
            basis[i][j] = 2*coded[2*j]+coded[2*j+1];
    }
    TxConfig cfg;
    cfg.wid = 0;
    cfg.eom = false;
    const std::vector<uint8_t> probe{0x92, 0x73, 0x50, 0x19, 0xe7};
    const auto tx = tx_symbols(cfg, probe);
    const auto offset = tx_preamble(cfg).size();
    if (tx.size() != offset+1280) return 4;
    const auto h = srrc_taps(4, 8, kRolloff);
    if (h.size() != 65 || std::fwrite(basis, 1, 1600, stdout) != 1600) return 5;
    for (int j = 0; j < 40; ++j) {
        int actual = 0;
        for (int i = 0; i < 40; ++i)
            if (probe[4-i/8] & (1 << (i%8))) actual ^= basis[i][j];
        for (int d = 0; d < 4; ++d) {
            cplx pulse[189]{};
            for (int k = 0; k < 32; ++k) {
                auto point = psk8(walsh_scrambler()[32*j+k] + walsh_chip(d, j == 39, k));
                if (d == actual && point != tx[offset+32*j+k]) return 6;
                for (int t = 0; t < 65; ++t) pulse[4*k+t] += h[t]*point;
            }
            // Tap 32 is the center. Exclude both edges of the Walsh symbol.
            for (int t = 32; t < 96; ++t) {
                const auto z = pulse[t+32];
                const double pair[]{z.real(), z.imag()};
                if (std::fwrite(pair, sizeof(double), 2, stdout) != 2) return 7;
            }
        }
    }
    return std::fflush(stdout) == 0 ? 0 : 8;
}
