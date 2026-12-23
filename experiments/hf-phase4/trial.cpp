// Offline #72 experiment. One immutable waveform for all six receiver calls.
#include "api/modem.h"
#include "channel/appe_channel.h"
#include <algorithm>
#include <chrono>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <sys/resource.h>

using namespace m110a::api;
using Clock = std::chrono::steady_clock;
using Policy = m110a::FeedbackPolicy;
constexpr int fs = 48000;

struct Case {
    Mode mode;
    const char* name;
    int bytes;
    double delay_ms, spread, snr;
};

constexpr Case modes[] = {
    {Mode::M4800_SHORT, "4800S", 1800, 2, 0.5, 27},
    {Mode::M2400_LONG, "2400L", 1800, 2, 1, 18},
    {Mode::M150_LONG, "150L", 112, 5, 5, 5},
    {Mode::M300_LONG, "300L", 225, 5, 5, 7}
};

Samples capture(const Case& c, const std::string& profile, unsigned seed) {
    TxConfig cfg;
    cfg.sample_rate = fs;
    cfg.mode = c.mode;
    std::vector<uint8_t> payload(c.bytes);
    uint32_t state = seed;
    for (auto& byte : payload) {
        state = 1664525u*state + 1013904223u;
        byte = state >> 24;
    }
    payload.back() |= 1;
    auto encoded = ModemTX(cfg).encode(payload);
    if (!encoded.ok()) throw std::runtime_error("encode failed");
    const auto& tx = encoded.value();
    std::vector<double> input(tx.size()+4*fs);
    std::copy(tx.begin(), tx.end(), input.begin()+fs);
    appe::Config ch;
    ch.seed = seed + 1000000;
    if (profile == "fade" || profile == "stress") {
        ch.paths = {{0,0,c.spread,0}, {c.delay_ms,0,c.spread,0}};
        ch.snr_db = c.snr - (profile == "stress" ? 4 : 0);
    } else if (profile == "awgn") ch.snr_db = c.snr;
    else if (profile == "bad") ch.snr_db = -20;
    else if (profile != "clean") throw std::invalid_argument("profile");
    appe::Stats stats{};
    auto audio = appe::apply(input,fs,ch,stats);
    return Samples(audio.begin(),audio.end());
}

long micros(Clock::duration d) {
    return std::chrono::duration_cast<std::chrono::microseconds>(d).count();
}

void replay(const Samples& audio, bool stream, Policy policy, const char* label, std::ostream& out) {
    RxConfig config;
    config.mode = Mode::AUTO;
    config.sample_rate = fs;
    config.equalizer = Equalizer::MMSE;
    auto stats = std::make_shared<m110a::FeedbackStats>();
    config.mmse_feedback = {policy, stats};
    const auto start = Clock::now();
    const auto cpu = std::clock();
    ModemRX rx(config);
    DecodeResult result;
    long peak_push = 0, flush = 0, over_budget = 0;
    long first = -1, backlog = 0, worst = 0;
    size_t blocks = 0;
    std::vector<uint8_t> bytes;
    bool stream_eom = false, passes = true;
    if (!stream) {
        result = rx.decode(audio);
        bytes = result.data;
        passes = result.success;
    } else {
        rx.start();
        auto drain = [&](size_t pushed) {
            for (auto& block : rx.take_blocks()) {
                if (block.index != blocks++) throw std::runtime_error("nonconsecutive blocks");
                if (first < 0 && !block.data.empty()) first = static_cast<long>(pushed);
                bytes.insert(bytes.end(),block.data.begin(),block.data.end());
                passes = passes && block.passes;
                stream_eom |= block.eom;
            }
        };
        for (size_t i=0; i<audio.size(); i+=480) {
            const size_t end = std::min(i+480,audio.size());
            const auto tick = Clock::now();
            if (!rx.push_samples(Samples(audio.begin()+i,audio.begin()+end)).ok())
                throw std::runtime_error("push failed");
            drain(end);
            const auto elapsed = micros(Clock::now()-tick);
            peak_push = std::max(peak_push, elapsed);
            if (elapsed > 10000) ++over_budget;
            backlog = std::max(0L,backlog + elapsed - long((end-i)*1000000/fs));
            worst = std::max(worst,backlog);
        }
        const auto last = Clock::now();
        result = rx.finish();
        drain(audio.size());
        flush = micros(Clock::now()-last);
        worst = std::max(worst,backlog + flush);
        passes = passes && result.success && blocks > 0;
    }
    auto wall = micros(Clock::now()-start);
    auto cpu_us = long(1000000.0*(std::clock()-cpu)/CLOCKS_PER_SEC);
    struct rusage usage{};
    if (getrusage(RUSAGE_SELF,&usage)) throw std::runtime_error("getrusage");
    out << (stream ? "stream" : "file") << '\t' << label << '\t' << mode_name(result.mode)
        << '\t' << passes << '\t' << (stream ? stream_eom : result.eom_detected)
        << '\t' << blocks << '\t' << first << '\t' << worst << '\t' << wall << '\t' << cpu_us
        << '\t' << usage.ru_maxrss << '\t' << stats->frames << '\t' << stats->reduced << '\t'
        << stats->retries << '\t' << stats->selected << '\t' << peak_push << '\t'
        << over_budget << '\t' << flush << '\t';
    for (auto byte : bytes) out << std::hex << std::setfill('0') << std::setw(2) << unsigned(byte);
    out << std::dec << '\n';
}

int main(int argc, char** argv) {
    if (argc != 5) return 2;
    const std::string mode = argv[1], profile = argv[2];
    unsigned seed = std::stoul(argv[3]);
    for (const auto& c : modes) {
        if (mode != c.name) continue;
        const Samples audio = capture(c,profile,seed);
        std::ofstream out(std::string(argv[4])+"/result.tsv");
        out.exceptions(std::ios::badbit | std::ios::failbit);
        uint64_t fingerprint = 14695981039346656037ULL;
        const auto* raw = reinterpret_cast<const unsigned char*>(audio.data());
        for (size_t i = 0; i < sizeof(audio[0])*audio.size(); ++i)
            fingerprint = (fingerprint ^ raw[i]) * 1099511628211ULL;
        out << mode << '\t' << profile << '\t' << seed << '\t' << audio.size() << '\t' << fingerprint << '\n';
        const Policy policies[] = {Policy::Stock, Policy::Guarded4800, Policy::ProbeGuided};
        const char* labels[] = {"stock","guarded","guided"};
        for (bool stream : {false,true}) {
            for (int i=0; i<3; ++i) {
                const auto j = (i+seed)%3;
                replay(audio,stream,policies[j],labels[j],out);
            }
        }
        out.close();
        return 0;
    }
    return 2;
}
