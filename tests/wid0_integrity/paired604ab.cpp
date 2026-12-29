// SPDX-License-Identifier: GPL-3.0-or-later
// WID 0 synthetic paired fixture adapted from the research bench.
#include <time.h>
#include <sys/resource.h>
#include <cstdio>
inline int draw_order, mask604;
inline long payload604;
inline bool flat604;
inline long long stamp(clockid_t clock=CLOCK_THREAD_CPUTIME_ID){
    timespec t{};clock_gettime(clock,&t);return 1000000000LL*t.tv_sec+t.tv_nsec;
}
#include "channel/appe_channel.h"
#include "m110d/appd_rx.h"


#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <limits>
#include <fstream>
#include <string>

using namespace m110d;

namespace {

constexpr int kSampleRate = 9600;
int kLongInterleaver = 3;
int kPreambleFrames = 20;

void append_field(std::vector<cplx>& chips, const int* pn, int value, int n) {
    std::vector<int> dibits(n);
    for (int i = 0; i < n; ++i) dibits[i] = (value >> (2 * (n - 1 - i))) & 3;
    const auto section = walsh_section(pn, dibits.data(), n, true);
    for (int chip : section) chips.push_back(psk8(chip));
}

int preamble_count(int count) {
    for (int b = count; b < 256; b += 32) {
        int decoded = -1;
        if (count_from_bits(b, decoded) && decoded == count) return b;
    }
    std::abort();
}

int wid_field(int wid, int interleaver) {
    for (int b = 0; b < 1024; ++b) {
        const auto w = wid_from_bits(b);
        if (w.waveform == wid && w.interleaver == interleaver && w.constraint == 7 && w.checksum_ok) return b;
    }
    std::abort();
}

std::vector<double> burst(const std::string& payload, int wid) {
    constexpr int sps = kSampleRate / 2400;
    std::vector<cplx> chips;
    for (int count = kPreambleFrames - 1; count >= 0; --count) {
        const auto fixed = walsh_section(kFixedPN, kFixedNine, 9, true);
        for (int chip : fixed) chips.push_back(psk8(chip));
        append_field(chips, kCountPN, preamble_count(count), kCountSyms);
        append_field(chips, kWidPN, wid_field(wid, kLongInterleaver), kWidSyms);
    }
    payload604=kSampleRate/5+chips.size()*sps;
    std::vector<int> bits;
    for (unsigned char byte : payload)
        for (int i = 7; i >= 0; --i) bits.push_back((byte >> i) & 1);
    for (int i = 31; i >= 0; --i) bits.push_back((kEOM >> i) & 1);
    const auto& p = *interleaver_params(wid, kLongInterleaver);
    while (bits.size() % p.input_bits) bits.push_back(0);
    const auto code = ConvCode::make(false);
    const auto& wp = *waveform_params(wid);
    const auto probe = mini_probe(wp.K, false);
    const auto boundary = mini_probe(wp.K, true);
    if (wp.bits_per_sym != 0) chips.insert(chips.end(), probe.begin(), probe.end());
    const int puncture_period = (int)std::strlen(wp.punct_t1);
    for (size_t block = 0; block < bits.size(); block += p.input_bits) {
        auto bit = [&](int i) { return bits[block + (i + p.input_bits) % p.input_bits]; };
        std::vector<int> symbols(p.bits);
        int coded_bits = 0;
        auto write_bit = [&](int b) {
            if (coded_bits >= p.bits) throw std::logic_error("interleaver bit count exceeded");
            symbols[((long)coded_bits++ * p.increment) % p.bits] = b;
        };
        for (int j = 0; j < p.input_bits; ++j) {
            int history = 0;
            for (int delay = 1; delay <= 6; ++delay)
                history |= bit(j + 6 - delay) << (delay - 1);
            const int pair = code.out(history, bit(j + 6));
            for (int rep = 0; rep < wp.repeats; ++rep) {
                const int column = (j * wp.repeats + rep) % puncture_period;
                if (wp.punct_t1[column] == '1') write_bit(pair & 1);
                if (wp.punct_t2[column] == '1') write_bit((pair >> 1) & 1);
            }
        }
        if (coded_bits != p.bits) throw std::logic_error("interleaver bit count mismatch");
        if (wid == 0) {
            for (int j = 0; j < p.bits / 2; ++j) {
                const int dibit = 2 * symbols[2 * j] + symbols[2 * j + 1];
                for (int c = 0; c < kWalshLen; ++c) {
                    const int pn = walsh_scrambler()[(j * kWalshLen + c) % kWalshScrLen];
                    chips.push_back(psk8((pn + walsh_chip(dibit, j == p.bits / 2 - 1, c)) % 8));
                }
            }
        } else {
            for (int frame = 0; frame < p.frames; ++frame) {
                DataScrambler scr;
                for (int i = 0; i < wp.U; ++i) {
                    if (wp.bits_per_sym == 1) {
                        chips.push_back(psk8(scr.value3() + 4 * symbols[frame * wp.U + i]));
                        scr.shift(3);
                    } else {
                        int value = 0;
                        const int first_bit = (frame * wp.U + i) * wp.bits_per_sym;
                        for (int b = 0; b < wp.bits_per_sym; ++b)
                            value = (value << 1) | symbols[first_bit + b];
                        chips.push_back(data_point(wp.bits_per_sym, value, scr.reg & ((1u << wp.bits_per_sym) - 1)));
                        scr.shift(wp.bits_per_sym);
                    }
                }
                const auto& after = frame + 1 == p.frames ? boundary : probe;
                chips.insert(chips.end(), after.begin(), after.end());
            }
        }
    }
    const auto taps = srrc_taps(sps, 8, kRolloff);
    constexpr size_t lead = kSampleRate / 5;
    std::vector<cplx> bb(2 * lead + chips.size() * sps);
    for (size_t i = 0; i < chips.size(); ++i) {
        const size_t start = lead + i * sps - taps.size() / 2;
        const cplx point = chips[i];
        for (size_t j = 0; j < taps.size(); ++j) bb[start + j] += point * taps[j];
    }
    std::vector<double> audio(bb.size());
    double peak = 0;
    for (size_t i = 0; i < bb.size(); ++i) {
        const double phase = 2.0 * M_PI * kCarrierHz * (i % kSampleRate) / kSampleRate;
        audio[i] = (bb[i] * std::polar(1.0, phase)).real();
        peak = std::max(peak, std::abs(double(audio[i])));
    }
    for (auto& value : audio) value *= 0.9 / peak;
    return audio;
}

}  // namespace


int main(int argc, char **argv) {
    if (argc!=14) return 2;
    draw_order=std::stoi(argv[12]); mask604=draw_order/10; draw_order%=10;
    int seed=std::stoi(argv[1]);
    bool small=std::string(argv[2])=="short";
    if (small) {kPreambleFrames=3; kLongInterleaver=1;}
    appe::Rng rng(seed,13);
    int size=small ? 12+int(rng.uniform()*49) : 120;
    std::string payload;
    while (int(payload.size())<size) payload+=char(32+int(rng.uniform()*95));
    for(unsigned char b:payload) std::printf("%02x",b);
    std::puts("");
    if(std::string(argv[11])=="truth") return 0;
    appe::Config cfg;
    cfg.seed=seed; cfg.snr_db=std::stod(argv[3]);
    cfg.foff_hz=std::stod(argv[4]); cfg.ppm=std::stod(argv[5]);

    cfg.paths={{0,0,0.5,0},{std::stod(argv[6]),std::stod(argv[7]),0.5,0}};
    cfg.bp_lo_hz=std::stod(argv[8]);cfg.bp_hi_hz=std::stod(argv[9]);
    std::string mode=argv[10];
    if(mode=="single")cfg.paths.resize(1);
    appe::Stats stats;
    auto audio=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
    if(mode=="null"){
        appe::Rng noise(seed,1);
        for(double &v:audio)v=std::sqrt(stats.noise_var)*noise.normal();
        appe::run_biquads(appe::audio_filter(cfg,kSampleRate),audio);
    }

    std::ofstream wave(argv[13],std::ios::binary);
    wave.write(reinterpret_cast<const char*>(audio.data()),audio.size()*sizeof(double));
    wave.close();
    if(!wave)return 4;
    for(int arm=0;arm<2;arm++) {
        flat604=arm==1;
        auto w=stamp(CLOCK_MONOTONIC),c=stamp();
        auto r=AppDRx(RxOptions{}).run(audio,kSampleRate);
        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;
        bool id=r.wid.waveform==0 && r.wid.checksum_ok && r.wid.interleaver==kLongInterleaver;
        rusage u{};getrusage(RUSAGE_SELF,&u);
        std::printf("%d %d %d %d %ld %d %lld %lld %ld ",arm,r.acquired,id,r.eom,
                    r.eom_bit,r.blocks_decoded,cpu,wall,u.ru_maxrss);
        for(unsigned char b:r.bytes)std::printf("%02x",b);
        std::puts("");
    }
}
