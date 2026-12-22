// Closed-form index check independent of the receiver's iterative matrix walks.
// This is an adapter qualification test, with no RF or received data.
#include "modem/multimode_interleaver.h"
#include "equalizer/mmse_turbo.h"
#include <iostream>
#include <stdexcept>
#include <vector>

using namespace m110a;
static void expect(bool good, const char* what) {
    if (!good) throw std::runtime_error(what);
}

int main() {
    struct Test {
        ModeId id;
        int columns, column_delta, frames, repeats;
    };
    const Test tests[] = {
        {ModeId::M150S, 18, 1, 36, 4}, {ModeId::M150L, 144, 127, 288, 4},
        {ModeId::M300S, 18, 1, 36, 2}, {ModeId::M300L, 144, 127, 288, 2},
        {ModeId::M600S, 18, 1, 36, 1}, {ModeId::M600L, 144, 127, 288, 1},
        {ModeId::M1200S, 36, 19, 36, 1}, {ModeId::M1200L, 288, 271, 288, 1},
        {ModeId::M2400S, 72, 55, 30, 1}, {ModeId::M2400L, 576, 559, 240, 1}
    };
    for (const auto& t : tests) {
        const auto& cfg = ModeDatabase::get(t.id);
        const int coded = cfg.unknown_data_len * cfg.bits_per_symbol;
        const int bits = t.columns * 40;
        expect(cfg.symbol_repetition == t.repeats && t.frames * coded == bits,
               "coded bits per frame or repetition");
        mmse::MmseTurbo eq(t.id, t.frames, mmse::Options{});
        expect(eq.stream_supported() && eq.stream_lookahead_frames() == 5, "stream geometry");
        MultiModeInterleaver il(t.id);
        expect(il.block_size() == bits, "interleaver length");
        int block = 0;
        for (const int used : {bits, bits, bits - coded, coded}) {
            std::vector<float> input(bits, 0), expected(bits, 0);
            for (int i = 0; i < used; ++i) input[i] = float(block * bits + i + 1);
            for (int j = 0; j < bits; ++j) {
                // Load row stride 9 has inverse 9 modulo 40. The read starts in
                // the next column at each wrap of the 40 output rows.
                const int row = j % 40;
                const int col = (j / 40 + t.column_delta * row) % t.columns;
                expected[j] = input[40 * col + (9 * row) % 40];
            }
            expect(il.interleave_float(input) == expected, "coded bit permutation");
            expect(il.deinterleave_float(expected) == input, "inverse permutation");
            ++block;
        }
        // In a repeated mode each (G1,G2) pair repeats as a pair. Check all
        // copies survive a round trip with opposite-sign evidence on the two bits.
        std::vector<float> repeated(bits);
        for (int i = 0; i < bits; ++i)
            repeated[i] = float((i / (2 * t.repeats) + 1) * (i % 2 ? -1 : 1));
        const auto soft = il.deinterleave_float(il.interleave_float(repeated));
        for (int j = 0; j < bits / (2 * t.repeats); ++j) {
            float a = 0, b = 0;
            for (int k = 0; k < t.repeats; ++k) {
                a += soft[2 * (j * t.repeats + k)];
                b += soft[2 * (j * t.repeats + k) + 1];
            }
            expect(a == t.repeats * (j + 1) && b == -a, "repeated pair order");
        }
        std::cout << cfg.name << " " << t.frames << " frames " << bits << " coded bits OK\n";
    }
    return 0;
}
