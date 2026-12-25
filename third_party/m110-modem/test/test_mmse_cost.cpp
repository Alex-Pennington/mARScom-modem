/**
 * @file test_mmse_cost.cpp
 * @brief What the MMSE turbo equaliser's decode costs, counted in multiply-adds, not timed.
 *
 * MmseTurbo counts the complex multiply-adds of its loops (mmse::Work): the channel fit's frame
 * moments, normal equations and their solution, the equaliser's filter and the BCJR. The count
 * is the same on every host, so this holds on a loaded machine where a time would not.
 *
 * The transmitter's symbols of 600S, 1200S and 2400S (short interleaver) and of 600L go through two
 * paths 5 symbols apart, the second at 0.7 with a slow phase turn, and noise 20 dB down, into the
 * equaliser. Checks, per mode:
 *   1. the block form (stream_next), eight blocks of 0.6 s (two of 4.8 s for 600L): every info bit
 *      decodes, and the work per symbol is under a bound a little above its value today, so a
 *      change that makes the decode dearer fails here;
 *   2. the same with one filter per symbol and three profile passes in every block
 *      (mmse::Options::block_filter off, stream_profile_passes = profile_passes: the equaliser
 *      before the block filter) also decodes, and costs at least 2.5 times the default;
 *   3. the whole-record form (run): decodes, under its bound, and the form with the span chosen from
 *      every frame and one filter per symbol costs at least 1.5 times the default;
 *   4. the block form's work is the same for every block after the first (it does not grow with
 *      the length of the message).
 *
 * Run: test_mmse_cost             (exit 0 when every mode passes)
 */

#include "equalizer/mmse_turbo.h"
#include "modem/m110a_codec.h"
#include "modem/viterbi.h"
#include <cmath>
#include <cstdio>
#include <vector>

using namespace m110a;

namespace {

struct Signal {
    std::vector<int> bits;
    std::vector<mmse::cf> rx;
};

Signal make(ModeId id, int frames, int blocks) {
    const auto& cfg = ModeDatabase::get(id);
    Signal s;
    s.bits.resize(static_cast<size_t>(blocks * frames * cfg.unknown_data_len * cfg.bits_per_symbol /
                                      (2 * cfg.symbol_repetition)));
    uint32_t state = 0x5eed110au;
    auto next = [&] { state = state * 1664525u + 1013904223u; return state; };
    for (auto& b : s.bits) b = static_cast<int>(next() >> 31);
    M110ACodec codec(id);
    const auto tx = codec.encode_bits_with_probes(s.bits, false);
    s.rx.resize(tx.size());
    for (size_t i = 0; i < tx.size(); i++) {
        mmse::cd v(tx[i].real(), tx[i].imag());
        if (i >= 5)
            v += 0.7 * std::polar(1.0, 2.0 * M_PI * 0.2 * double(i) / 2400.0) * mmse::cd(tx[i - 5].real(), tx[i - 5].imag());
        // noise: uniform, variance 0.01 per symbol (20 dB under the first path)
        const double a = (double(next() >> 8) / 16777216.0 - 0.5), b = (double(next() >> 8) / 16777216.0 - 0.5);
        v += std::sqrt(0.06) * mmse::cd(a, b);
        s.rx[i] = mmse::cf(float(v.real()), float(v.imag()));
    }
    return s;
}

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

struct Run {
    size_t errors = 0;
    uint64_t work = 0;
    std::vector<uint64_t> per_block;   // block form: the work of each block
};

Run stream(ModeId id, int frames, const Signal& s, const mmse::Options& o) {
    mmse::MmseTurbo eq(id, frames, o);
    Run r;
    std::vector<soft_bit_t> soft;
    eq.stream_begin();
    eq.stream_push(s.rx.data(), s.rx.size());
    mmse::MmseTurbo::BlockOut bo;
    uint64_t before = 0;
    while (eq.stream_next(true, true, bo)) {
        soft.insert(soft.end(), bo.soft.begin(), bo.soft.end());
        r.per_block.push_back(eq.work().madds() - before);
        before = eq.work().madds();
    }
    r.errors = bit_errors(id, soft, s.bits);
    r.work = eq.work().madds();
    return r;
}

Run whole(ModeId id, int frames, const Signal& s, const mmse::Options& o) {
    mmse::MmseTurbo eq(id, frames, o);
    mmse::Result res;
    Run r;
    if (!eq.run(s.rx, res)) { r.errors = s.bits.size(); return r; }
    r.errors = bit_errors(id, res.soft, s.bits);
    r.work = eq.work().madds();
    return r;
}

}  // namespace

int main() {
    struct Test {
        ModeId id;
        const char* name;
        int frames, blocks;
        double stream_bound, whole_bound;   // multiply-adds per symbol
    };
    const Test tests[] = {{ModeId::M600S, "600S", 36, 8, 19800, 6200},
                          {ModeId::M1200S, "1200S", 36, 8, 20200, 6500},
                          {ModeId::M2400S, "2400S", 30, 8, 20000, 6000},
                          {ModeId::M600L, "600L", 288, 2, 21600, 6300}};
    int failed = 0;
    for (const auto& t : tests) {
        int f = 0;
        auto check = [&](bool ok, const char* what) {
            if (!ok) { printf("%-6s %s ... FAIL\n", t.name, what); f++; }
        };
        const Signal s = make(t.id, t.frames, t.blocks);
        const double syms = double(s.rx.size());
        mmse::Options def, old;
        old.block_filter = false;
        old.stream_profile_passes = old.profile_passes;
        old.span_step = 1;
        const Run sn = stream(t.id, t.frames, s, def), so = stream(t.id, t.frames, s, old);
        const Run wn = whole(t.id, t.frames, s, def), wo = whole(t.id, t.frames, s, old);
        check(sn.errors == 0, "block form decodes");
        check(so.errors == 0, "block form, one filter per symbol, decodes");
        check(wn.errors == 0, "whole record decodes");
        check(wo.errors == 0, "whole record, one filter per symbol, decodes");
        check(double(sn.work) / syms <= t.stream_bound, "block form: work per symbol under its bound");
        check(double(so.work) >= 2.5 * double(sn.work), "block form: one filter per symbol costs 2.5 times more");
        check(double(wn.work) / syms <= t.whole_bound, "whole record: work per symbol under its bound");
        check(double(wo.work) >= 1.5 * double(wn.work), "whole record: the form before costs 1.5 times more");
        // (the first block also chooses the span, and the last has no lookahead)
        bool flat = sn.per_block.size() >= static_cast<size_t>(t.blocks);
        for (size_t b = 2; flat && b + 1 < sn.per_block.size(); b++) flat = sn.per_block[b] == sn.per_block[1];
        check(flat, "block form: the same work for every block after the first");
        printf("%-6s per symbol: block form %.0f (one filter per symbol %.0f, x%.2f), whole record %.0f (before %.0f, x%.2f)%s\n",
               t.name, double(sn.work) / syms, double(so.work) / syms, double(so.work) / double(sn.work),
               double(wn.work) / syms, double(wo.work) / syms, double(wo.work) / double(wn.work), f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}
