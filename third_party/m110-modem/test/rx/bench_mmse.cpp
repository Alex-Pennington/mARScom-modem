// bench_mmse - cost and output of the MMSE turbo equaliser (src/equalizer/mmse_turbo.h) alone.
//
// usage: bench_mmse [--modes 600S,1200S,...] [--chan clean,awgn,f2,f5] [--secs N] [--seed N]
//                   [--snr DB] [--legacy] [--work] [--dump DIR]
//
// The transmitter's symbols (M110ACodec, random payload) go through a symbol-spaced channel and
// into MmseTurbo, whole record (run, as ModemRX::decode calls it) and block by block (stream_next,
// as the streaming receiver calls it). No audio front end, so the times are the equaliser's own.
//   clean  no channel, no noise
//   awgn   white noise
//   f2     two equal Rayleigh paths 5 symbols (2.1 ms) apart, 1 Hz spread, and noise
//   f5     the same, 12 symbols (5 ms) apart
// The default --snr is the mode's (white noise a little above its cliff, fading where the DFE loses it).
//
// One line per mode, channel and form: taps, CPU seconds, CPU seconds per second of signal, the
// work the equaliser counted (mmse::Work, in millions of complex multiply-adds, and per symbol),
// info bit errors after the Viterbi decoder, mean post-equalisation noise, and an FNV-1a hash of
// the soft bits and of the equalised symbols' float bits. The hashes are equal between two builds
// exactly when the outputs are; --dump writes both outputs raw for a numerical comparison.
//   --work    a second line per form: the work by part, in millions
//   --legacy  one filter per symbol, three profile passes in every block and the span from every frame
//             (mmse::Options::block_filter off, stream_profile_passes = profile_passes, span_step 1):
//             the equaliser before the block filter
//
// CPU time is a measurement of the host and is not asserted anywhere; test_mmse_cost asserts the
// counted work.

#include "equalizer/mmse_turbo.h"
#include "modem/m110a_codec.h"
#include "modem/viterbi.h"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <string>
#include <vector>

using namespace m110a;

namespace {

struct Rng {
    uint64_t s;
    explicit Rng(uint64_t seed) : s(seed * 0x9E3779B97F4A7C15ull + 0xD1B54A32D192ED03ull) {}
    uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
    double uni() { return double(next() >> 11) * (1.0 / 9007199254740992.0); }
    double gauss() { return std::sqrt(-2.0 * std::log(uni() + 1e-300)) * std::cos(2.0 * M_PI * uni()); }
};

double cpu_now() {
    timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t);
    return double(t.tv_sec) + 1e-9 * double(t.tv_nsec);
}

uint64_t fnv(const void* p, size_t n, uint64_t h = 1469598103934665603ull) {
    const uint8_t* b = static_cast<const uint8_t*>(p);
    for (size_t i = 0; i < n; i++) { h ^= b[i]; h *= 1099511628211ull; }
    return h;
}

struct ModeRow { const char* name; ModeId id; int frames; double awgn_db, fade_db; };
const ModeRow MODES[] = {
    {"150S", ModeId::M150S, 36, 0, 6},     {"300S", ModeId::M300S, 36, 2, 8},
    {"600S", ModeId::M600S, 36, 4, 10},    {"1200S", ModeId::M1200S, 36, 7, 14},
    {"2400S", ModeId::M2400S, 30, 11, 18}, {"150L", ModeId::M150L, 288, 0, 6},
    {"300L", ModeId::M300L, 288, 2, 8},    {"600L", ModeId::M600L, 288, 4, 8},
    {"1200L", ModeId::M1200L, 288, 7, 12}, {"2400L", ModeId::M2400L, 240, 11, 16}};

/// A Rayleigh path gain per symbol: twelve tones inside +/- spread/2 Hz, unit mean power
std::vector<mmse::cd> fading(size_t n, double spread_hz, Rng& rng) {
    const int K = 12;
    double f[K], ph[K];
    for (int k = 0; k < K; k++) { f[k] = (rng.uni() - 0.5) * spread_hz; ph[k] = 2.0 * M_PI * rng.uni(); }
    std::vector<mmse::cd> g(n);
    for (size_t i = 0; i < n; i++) {
        mmse::cd a = 0;
        for (int k = 0; k < K; k++) a += std::polar(1.0, 2.0 * M_PI * f[k] * double(i) / 2400.0 + ph[k]);
        g[i] = a / std::sqrt(double(K));
    }
    return g;
}

std::vector<mmse::cf> channel(const std::vector<complex_t>& tx, const std::string& chan, double snr_db, uint64_t seed) {
    Rng rng(seed);
    const size_t n = tx.size();
    std::vector<mmse::cd> y(n);
    if (chan == "f2" || chan == "f5") {
        const size_t d = chan == "f2" ? 5 : 12;
        const auto g1 = fading(n, 1.0, rng), g2 = fading(n, 1.0, rng);
        for (size_t i = 0; i < n; i++) {
            mmse::cd a = g1[i] * mmse::cd(tx[i].real(), tx[i].imag());
            if (i >= d) a += g2[i] * mmse::cd(tx[i - d].real(), tx[i - d].imag());
            y[i] = a * std::sqrt(0.5);
        }
    } else {
        for (size_t i = 0; i < n; i++) y[i] = mmse::cd(tx[i].real(), tx[i].imag());
    }
    std::vector<mmse::cf> out(n);
    const double sd = chan == "clean" ? 0.0 : std::sqrt(0.5 * std::pow(10.0, -snr_db / 10.0));
    for (size_t i = 0; i < n; i++) {
        const mmse::cd v = y[i] + sd * mmse::cd(rng.gauss(), rng.gauss());
        out[i] = mmse::cf(float(v.real()), float(v.imag()));
    }
    return out;
}

/// Info bit errors of the soft bits (interleaver blocks, demap order) against the payload
size_t bit_errors(ModeId id, const std::vector<soft_bit_t>& soft, const std::vector<int>& bits) {
    M110ACodec codec(id);
    ViterbiDecoder vit;
    std::vector<uint8_t> out;
    const size_t B = static_cast<size_t>(codec.block_size());
    for (size_t b = 0; b + B <= soft.size(); b += B) {
        const std::vector<soft_bit_t> blk(soft.begin() + long(b), soft.begin() + long(b + B));
        const auto v = codec.block_viterbi_input(blk);
        for (size_t i = 0; i + 1 < v.size(); i += 2) {
            const int bit = vit.decode_soft(v[i], v[i + 1]);
            if (bit >= 0) out.push_back(static_cast<uint8_t>(bit));
        }
    }
    for (uint8_t b : vit.flush_decoder()) out.push_back(b);
    size_t e = 0;
    const size_t n = std::min(out.size(), bits.size());
    for (size_t i = 0; i < n; i++) e += out[i] != static_cast<uint8_t>(bits[i]);
    return e + (bits.size() - n);
}

std::vector<std::string> split(const std::string& s) {
    std::vector<std::string> v;
    size_t a = 0;
    while (a <= s.size()) {
        const size_t b = s.find(',', a);
        v.push_back(s.substr(a, b == std::string::npos ? std::string::npos : b - a));
        if (b == std::string::npos) break;
        a = b + 1;
    }
    return v;
}

void dump(const std::string& dir, const std::string& tag, const std::vector<soft_bit_t>& soft,
          const std::vector<mmse::cf>& eq) {
    if (dir.empty()) return;
    std::ofstream a(dir + "/" + tag + ".soft", std::ios::binary), b(dir + "/" + tag + ".eq", std::ios::binary);
    a.write(reinterpret_cast<const char*>(soft.data()), long(soft.size() * sizeof(soft_bit_t)));
    b.write(reinterpret_cast<const char*>(eq.data()), long(eq.size() * sizeof(mmse::cf)));
}

void print_work(const mmse::Work& w) {
    printf("       work, millions: moments %.1f, assemble %.1f, solve %.1f, filter %.1f, decode %.1f; blocks %llu\n",
           double(w.moments) / 1e6, double(w.assemble) / 1e6, double(w.solve) / 1e6, double(w.filter) / 1e6,
           double(w.decode) / 1e6, (unsigned long long)w.blocks);
}

}  // namespace

int main(int argc, char** argv) {
    std::string modes = "600S,1200S,2400S", chans = "clean,awgn,f2,f5", dir;
    double secs = 20.0, snr = 1e9;
    uint64_t seed = 1;
    bool legacy = false, parts = false;
    for (int i = 1; i < argc; i++) {
        const std::string a = argv[i];
        auto val = [&]() -> std::string { if (i + 1 >= argc) exit(2); return argv[++i]; };
        if (a == "--modes") modes = val();
        else if (a == "--chan") chans = val();
        else if (a == "--secs") secs = atof(val().c_str());
        else if (a == "--seed") seed = strtoull(val().c_str(), nullptr, 10);
        else if (a == "--snr") snr = atof(val().c_str());
        else if (a == "--dump") dir = val();
        else if (a == "--legacy") legacy = true;
        else if (a == "--work") parts = true;
        else { fprintf(stderr, "usage: bench_mmse [--modes M,..] [--chan clean,awgn,f2,f5] [--secs N] [--seed N] [--snr DB] [--legacy] [--work] [--dump DIR]\n"); return 2; }
    }
    for (const auto& mname : split(modes)) {
        const ModeRow* row = nullptr;
        for (const auto& r : MODES) if (mname == r.name) row = &r;
        if (!row) { fprintf(stderr, "unknown mode %s\n", mname.c_str()); return 2; }
        const auto& cfg = ModeDatabase::get(row->id);
        const int P = cfg.unknown_data_len + cfg.known_data_len;
        // whole interleaver blocks
        const int blocks = std::max(2, int(secs * 2400.0 / (double(row->frames) * P) + 0.5));
        const int info = blocks * row->frames * cfg.unknown_data_len * cfg.bits_per_symbol / (2 * cfg.symbol_repetition);
        Rng rng(seed * 7919 + 17);
        std::vector<int> bits(static_cast<size_t>(info));
        for (auto& b : bits) b = int(rng.next() >> 63);
        M110ACodec codec(row->id);
        const auto tx = codec.encode_bits_with_probes(bits, false);
        const double audio = double(tx.size()) / 2400.0;
        for (const auto& chan : split(chans)) {
            const double db = snr < 1e8 ? snr : (chan == "awgn" ? row->awgn_db : row->fade_db);
            const auto rx = channel(tx, chan, db, seed * 1000003 + 11);
            mmse::Options o;
            if (legacy) { o.block_filter = false; o.stream_profile_passes = o.profile_passes; o.span_step = 1; }
            const std::string tag = mname + "-" + chan;
            {
                mmse::MmseTurbo eq(row->id, row->frames, o);
                mmse::Result r;
                const double t0 = cpu_now();
                const bool ok = eq.run(rx, r);
                const double t = cpu_now() - t0;
                double fn = 0;
                for (double v : r.frame_noise) fn += v;
                const double madd = double(eq.work().madds());
                printf("%-6s %-5s file   taps=%2d cpu=%7.3f s  %.4f cpu-s/s  work=%8.1f M  %6.0f /sym  errs=%5zu noise=%.4f soft=%016llx eq=%016llx%s\n",
                       mname.c_str(), chan.c_str(), eq.taps(), t, t / audio, madd / 1e6, madd / double(tx.size()),
                       bit_errors(row->id, r.soft, bits),
                       r.frame_noise.empty() ? 0.0 : fn / double(r.frame_noise.size()),
                       (unsigned long long)fnv(r.soft.data(), r.soft.size()),
                       (unsigned long long)fnv(r.eq.data(), r.eq.size() * sizeof(mmse::cf)), ok ? "" : " FAILED");
                if (parts) print_work(eq.work());
                dump(dir, tag + "-file", r.soft, r.eq);
            }
            {
                mmse::MmseTurbo eq(row->id, row->frames, o);
                std::vector<soft_bit_t> soft;
                std::vector<mmse::cf> sym;
                double fn = 0, t = 0;
                size_t nf = 0;
                eq.stream_begin();
                const size_t step = 24;   // 10 ms of symbols
                mmse::MmseTurbo::BlockOut bo;
                for (size_t a = 0; a < rx.size(); a += step) {
                    const size_t n = std::min(step, rx.size() - a);
                    const double t0 = cpu_now();
                    eq.stream_push(rx.data() + a, n);
                    const bool eof = a + n >= rx.size();
                    while (eq.stream_next(eof, eof, bo)) {
                        soft.insert(soft.end(), bo.soft.begin(), bo.soft.end());
                        sym.insert(sym.end(), bo.eq.begin(), bo.eq.end());
                        for (double v : bo.frame_noise) { fn += v; nf++; }
                    }
                    t += cpu_now() - t0;
                }
                const double madd = double(eq.work().madds());
                printf("%-6s %-5s stream taps=%2d cpu=%7.3f s  %.4f cpu-s/s  work=%8.1f M  %6.0f /sym  errs=%5zu noise=%.4f soft=%016llx eq=%016llx\n",
                       mname.c_str(), chan.c_str(), eq.taps(), t, t / audio, madd / 1e6, madd / double(tx.size()),
                       bit_errors(row->id, soft, bits), nf ? fn / double(nf) : 0.0,
                       (unsigned long long)fnv(soft.data(), soft.size()),
                       (unsigned long long)fnv(sym.data(), sym.size() * sizeof(mmse::cf)));
                if (parts) print_work(eq.work());
                dump(dir, tag + "-stream", soft, sym);
            }
            fflush(stdout);
        }
    }
    return 0;
}
