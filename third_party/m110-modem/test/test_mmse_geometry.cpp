/**
 * @file test_mmse_geometry.cpp
 * @brief The interleaver blocks the MMSE turbo equaliser reads, by closed-form index arithmetic.
 *
 * For every coded mode from 150 to 2400 bps, short and long interleaver, with no signal:
 *   - coded bits per frame times the frames of a block is the interleaver's length, and the mode's
 *     symbol repetition is the table's;
 *   - the block form of the equaliser applies (MmseTurbo::stream_supported) and looks five frames
 *     ahead;
 *   - MultiModeInterleaver's permutation and its inverse equal the closed form on full blocks and
 *     on blocks padded with zeros (rows are loaded with stride 9, whose inverse modulo 40 is 9, and
 *     read from the next column at each wrap of the 40 rows);
 *   - in a mode with symbol repetition, every copy of a (G1, G2) pair survives the round trip in
 *     pair order, which the equaliser's combining and its guard between blocks rely on;
 *   - the block form's guard: two blocks of the transmitter's symbols (no channel, no noise) go
 *     through MmseTurbo's block form, and the guard the first block leaves for the second block's
 *     BCJR is 48 trellis steps in every mode, also with symbol repetition, whose copies are summed
 *     before the decoder (96 LLRs before combining were 24 steps at 300 bps and 12 at 150 bps;
 *     mmse::Options::repeat_guard = false still gives those).
 * The 75 bps Walsh modes are not read by this equaliser.
 *
 * Run: test_mmse_geometry         (exit 0 when every mode passes)
 */

#include "equalizer/mmse_turbo.h"
#include "modem/m110a_codec.h"
#include "modem/multimode_interleaver.h"
#include <cstdio>
#include <vector>

using namespace m110a;

/// Trellis steps of the guard after the first of two blocks, sent clean, in the block form
static size_t guard_steps(ModeId id, int frames, bool repeat_guard) {
    const auto& cfg = ModeDatabase::get(id);
    const int info = frames * cfg.unknown_data_len * cfg.bits_per_symbol / (2 * cfg.symbol_repetition);
    std::vector<int> bits(static_cast<size_t>(2 * info));
    uint32_t state = 0xaba10978;
    for (auto& b : bits) {
        state = state * 1664525u + 1013904223u;
        b = static_cast<int>(state >> 31);
    }
    M110ACodec codec(id);
    const auto symbols = codec.encode_bits_with_probes(bits, false);
    mmse::Options o;
    o.repeat_guard = repeat_guard;
    mmse::MmseTurbo eq(id, frames, o);
    eq.stream_begin();
    eq.stream_push(symbols.data(), symbols.size());
    mmse::MmseTurbo::BlockOut out;
    if (!eq.stream_next(false, false, out)) return 0;
    return eq.stream_guard_steps();
}

int main() {
    struct Test {
        ModeId id;
        int columns, column_delta, frames, repeats;
    };
    const Test tests[] = {{ModeId::M150S, 18, 1, 36, 4},    {ModeId::M150L, 144, 127, 288, 4},
                          {ModeId::M300S, 18, 1, 36, 2},    {ModeId::M300L, 144, 127, 288, 2},
                          {ModeId::M600S, 18, 1, 36, 1},    {ModeId::M600L, 144, 127, 288, 1},
                          {ModeId::M1200S, 36, 19, 36, 1},  {ModeId::M1200L, 288, 271, 288, 1},
                          {ModeId::M2400S, 72, 55, 30, 1},  {ModeId::M2400L, 576, 559, 240, 1}};
    int failed = 0;
    for (const auto& t : tests) {
        const auto& cfg = ModeDatabase::get(t.id);
        int f = 0;
        auto check = [&](bool ok, const char* what) {
            if (!ok) { printf("%-7s %s ... FAIL\n", cfg.name.c_str(), what); f++; }
        };
        const int coded = cfg.unknown_data_len * cfg.bits_per_symbol;
        const int bits = t.columns * 40;
        check(cfg.symbol_repetition == t.repeats && t.frames * coded == bits, "coded bits per frame and repetition");
        mmse::MmseTurbo eq(t.id, t.frames, mmse::Options{});
        check(eq.supported() && eq.stream_supported() && eq.stream_lookahead_frames() == 5, "block form and lookahead");
        MultiModeInterleaver il(t.id);
        check(il.block_size() == bits, "interleaver length");
        if (f == 0) {
            int block = 0;
            for (const int used : {bits, bits, bits - coded, coded}) {
                std::vector<float> input(bits, 0), expected(bits, 0);
                for (int i = 0; i < used; ++i) input[i] = float(block * bits + i + 1);
                for (int j = 0; j < bits; ++j) {
                    const int row = j % 40;
                    const int col = (j / 40 + t.column_delta * row) % t.columns;
                    expected[j] = input[40 * col + (9 * row) % 40];
                }
                check(il.interleave_float(input) == expected, "coded bit permutation");
                check(il.deinterleave_float(expected) == input, "inverse permutation");
                ++block;
            }
            // opposite-sign evidence on the two bits of each pair, the same on all its copies
            std::vector<float> repeated(bits);
            for (int i = 0; i < bits; ++i) repeated[i] = float((i / (2 * t.repeats) + 1) * (i % 2 ? -1 : 1));
            const auto soft = il.deinterleave_float(il.interleave_float(repeated));
            bool pairs = true;
            for (int j = 0; j < bits / (2 * t.repeats); ++j) {
                float a = 0, b = 0;
                for (int k = 0; k < t.repeats; ++k) {
                    a += soft[2 * (j * t.repeats + k)];
                    b += soft[2 * (j * t.repeats + k) + 1];
                }
                pairs = pairs && a == t.repeats * (j + 1) && b == -a;
            }
            check(pairs, "repeated pair order");
            check(guard_steps(t.id, t.frames, true) == 48, "guard of 48 trellis steps between blocks");
            check(guard_steps(t.id, t.frames, false) == static_cast<size_t>(48 / t.repeats),
                  "guard of 96 LLRs with repeat_guard off");
        }
        printf("%-7s %d frames, %d coded bits%s\n", cfg.name.c_str(), t.frames, bits, f ? " ... FAIL" : " ... ok");
        failed += f;
    }
    printf("%s\n", failed ? "FAILED" : "all passed");
    return failed ? 1 : 0;
}
