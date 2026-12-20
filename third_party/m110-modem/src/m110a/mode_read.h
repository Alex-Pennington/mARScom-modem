// Copyright (C) 2025 Phoenix Nest LLC
// Licensed under GPL-3.0-or-later - see LICENSE
/**
 * @file mode_read.h
 * @brief When one preamble frame's D1/D2 read may name the mode (AUTO).
 *
 * MIL-STD-188-110A Appendix C (C.5.2.2, Table C-VI as cited in mode_detector.h): D1 and D2
 * are 32-symbol Walsh patterns in every preamble frame, and every frame of one preamble
 * carries the same pair. A frame is read by correlating its D1 and D2 against the eight
 * patterns, each correlation normalised to 1.0 for a clean frame. On noise the normalised
 * correlation of one pattern is Rayleigh with a mean square of 1/32, so 0.60 is over 3
 * sigma for one pattern and 0.50 over 2.8 sigma.
 *
 * Over 2-path 5 ms 5 Hz fading, a frame in a fade reads a pair of the table from correlations
 * of 0.24 to 0.55 that the next frame does not repeat: a 150L preamble's frame read as 4800S
 * and as 1200H, and the chain that started there decoded the whole record as that mode
 * (docs/m110a-poor-channel.md, "AUTO mode read"). Reads over MODE_READ_RELIABLE are taken as
 * before. A weaker read names the mode only when another frame of the same preamble, read on
 * its own, gives the same pair with both correlations at least MODE_READ_CONFIRM.
 */
#ifndef M110A_MODE_READ_H
#define M110A_MODE_READ_H

namespace m110a {

constexpr float MODE_READ_RELIABLE = 0.60f;
constexpr float MODE_READ_CONFIRM = 0.50f;

/// A read whose D1 or D2 correlation is under MODE_READ_RELIABLE needs another frame's word
inline bool mode_read_weak(float d1_corr, float d2_corr) {
    return d1_corr < MODE_READ_RELIABLE || d2_corr < MODE_READ_RELIABLE;
}

/// Another frame's read confirms a weak one: the same D1 and D2, each correlated at least
/// MODE_READ_CONFIRM
inline bool mode_read_confirms(int d1, int d2, int other_d1, int other_d2,
                               float other_d1_corr, float other_d2_corr) {
    return other_d1 == d1 && other_d2 == d2 &&
           other_d1_corr >= MODE_READ_CONFIRM && other_d2_corr >= MODE_READ_CONFIRM;
}

} // namespace m110a

#endif // M110A_MODE_READ_H
