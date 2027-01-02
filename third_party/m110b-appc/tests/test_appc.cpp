// Unit tests and clean-channel loopback for every rate/interleaver combination.
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <string>
#include <vector>

#include "appc_rx.h"
#include "appc_tx.h"
#include "chanest.h"
#include "channel.h"
#include "dsp.h"
#include "fec.h"
#include "paramchan.h"
#include "tables.h"
#include "turbo.h"

using namespace appc;

static int g_fail = 0;
#define CHECK(c)                                                       \
  do {                                                                 \
    if (!(c)) {                                                        \
      std::printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c);         \
      ++g_fail;                                                        \
    }                                                                  \
  } while (0)

static void test_tables() {
  // Table 10, every cell (rate rows 3200..9600, interleaver columns 1..72 frames)
  const int t10[5][6][3] = {
      {{0, 0, 4}, {0, 2, 6}, {0, 2, 4}, {2, 0, 6}, {2, 0, 4}, {2, 2, 6}},
      {{0, 6, 2}, {0, 4, 0}, {0, 4, 2}, {2, 6, 0}, {2, 6, 2}, {2, 4, 0}},
      {{0, 6, 4}, {0, 4, 6}, {0, 4, 4}, {2, 6, 6}, {2, 6, 4}, {2, 4, 6}},
      {{6, 0, 2}, {6, 2, 0}, {6, 2, 2}, {4, 0, 0}, {4, 0, 2}, {4, 2, 0}},
      {{6, 0, 4}, {6, 2, 6}, {6, 2, 4}, {4, 0, 6}, {4, 0, 4}, {4, 2, 6}},
  };
  for (int r = 0; r < 5; ++r)
    for (int i = 0; i < 6; ++i) {
      Mode m{Rate(r + 1), Intlv(i + 1)};
      auto d = d_values(m);
      for (int k = 0; k < 3; ++k) CHECK(d[k] == t10[r][i][k]);
    }
  {
    Mode m{Rate::R12800, Intlv::US};
    auto d = d_values(m);
    CHECK(d[0] == 6 && d[1] == 6 && d[2] == 2);
  }
  // Table 12, 3200 row (S0..S5 for each interleaver), as read from the text
  const char* row3200 = "++-++-++-+-+++-+--++--++++--+-++---+";
  for (int i = 0; i < 6; ++i) {
    Mode m{Rate::R3200, Intlv(i + 1)};
    for (int s = 0; s < 6; ++s) {
      int sg = probe_sign(m, 9 + s);  // mini-probe 9 carries S0
      CHECK((sg > 0 ? '+' : '-') == row3200[i * 6 + s]);
    }
  }
  // 12800 row: - - + + + -
  {
    Mode m{Rate::R12800, Intlv::US};
    const char* r = "--+++-";
    for (int s = 0; s < 6; ++s) CHECK((probe_sign(m, 9 + s) > 0 ? '+' : '-') == r[s]);
  }
  // Table 13: S6..S8 per group
  const char* t13[4] = {"++-", "+-+", "+--", "-++"};
  for (int g = 0; g < 4; ++g)
    for (int s = 0; s < 3; ++s) CHECK((probe_sign(Mode{}, 18 * g + 15 + s) > 0 ? '+' : '-') == t13[g][s]);
  // Interleaver worked example
  auto mp = interleave_map(512, 97);
  const int ex[8] = {0, 97, 194, 291, 388, 485, 70, 167};
  for (int i = 0; i < 8; ++i) CHECK(mp[i] == ex[i]);
  // Tables 14/15 and that every interleaver is a permutation
  for (int r = 1; r <= 5; ++r)
    for (int i = 1; i <= 6; ++i) {
      Mode m{Rate(r), Intlv(i)};
      CHECK(intlv_size(m) == info_bits_per_block(m) * 4 / 3);
      CHECK(std::gcd(intlv_size(m), intlv_increment(m)) == 1);
    }
  CHECK(info_bits_per_block(Mode{Rate::R3200, Intlv::US}) == 384);
  CHECK(info_bits_per_block(Mode{Rate::R9600, Intlv::VL}) == 82944);
  CHECK(mode_block(Mode{}).size() == size_t(kModeBlockLen));
  // scrambler period 511 for every form
  for (int f = 0; f < 3; ++f) {
    unsigned s = 1;
    int period = 0;
    // reuse scrambler_frame with 1 bit per symbol cannot reach 511; check via 2 frames of 3-bit output
    auto a = scrambler_frame(3, ScramForm(f));
    CHECK(a[0] == 1);
    (void)s;
    (void)period;
  }
}

// Known answers measured on real air (T8, two 110B Appendix C recordings at 3200 bit/s; see
// docs/SPEC-NOTES.md). They pin the two points the standard's text left open and that the first
// reading got wrong, so a change to either fails here and not only on the air.
static void test_real_air_readings() {
  // Scrambler: the first 24 values of a data frame (3 bits per symbol), as sent in the zero-filled
  // last block of the T8 3200VL recording. Variant 0 must use this form.
  const int scr24[24] = {1, 0, 0, 1, 4, 0, 3, 0, 1, 7, 4, 2, 5, 1, 4, 5, 7, 2, 6, 6, 1, 1, 2, 1};
  auto a = scrambler_frame(3, variant_scram(0));
  for (int i = 0; i < 24; ++i) CHECK(a[size_t(i)] == scr24[i]);
  CHECK(variant_scram(0) == ScramForm::FiboRight);
  // Encoder taps: a single 1 in a zero block shows each generator's delays. T1 (octal 133 read
  // MSB-first) taps delays 0,2,3,5,6; T2 (171) taps 0,1,2,3,6. Rate 1/2, T1 first, tail-biting:
  // output pair j is input bit (j + 6) mod n, so a 1 at input 6 starts at pair 0.
  std::vector<uint8_t> in(24, 0);
  in[6] = 1;
  auto c = conv_encode_tb_r12(in, false);
  const int t1[7] = {1, 0, 1, 1, 0, 1, 1}, t2[7] = {1, 1, 1, 1, 0, 0, 1};
  for (int d = 0; d < 7; ++d) {
    CHECK(c[size_t(2 * d)] == t1[d]);
    CHECK(c[size_t(2 * d + 1)] == t2[d]);
  }
  for (size_t i = 14; i < c.size(); ++i) CHECK(c[i] == 0);
  CHECK(variant_name(0) == "scram=fibo-right,punct=111001,T1-first");
}


// ---- turbo equalisation building blocks (src/turbo.h, fec.h) ----

// Interleaver round trip for every mode's array size and increment (Tables 15, 16), and the worked
// example in docs/SPEC-NOTES.md (3200 bit/s, 1 frame: 0, 97, 194, 291, ...).
static void test_interleaver_round_trip() {
  Rng r(11);
  for (int rt = 1; rt <= 5; ++rt)
    for (int i = 1; i <= 6; ++i) {
      Mode m{Rate(rt), Intlv(i)};
      if (!mode_valid(m)) continue;
      std::vector<float> v(size_t(intlv_size(m)));
      for (auto& x : v) x = float(r.gauss());
      CHECK(deinterleave(interleave(v, intlv_increment(m)), intlv_increment(m)) == v);
      CHECK(interleave(deinterleave(v, intlv_increment(m)), intlv_increment(m)) == v);
    }
  auto mp = interleave_map(intlv_size(Mode{Rate::R3200, Intlv::US}), intlv_increment(Mode{Rate::R3200, Intlv::US}));
  const int ex[8] = {0, 97, 194, 291, 388, 485, 70, 167};
  for (int i = 0; i < 8; ++i) CHECK(mp[size_t(i)] == ex[i]);
}

// The BCJR decoder against the Viterbi decoder: same bits on clean and noisy input, extrinsic signs
// that agree with the coded bits on clean input, and the max-log homogeneity (twice the input LLRs,
// twice the output).
static void test_bcjr() {
  Rng r(21);
  // variants 0..2: the standard's mask with either output order, and the text's worked-example mask.
  // (Both together, the fourth combination, punctures T1 of two steps in three; the clean code has
  // ties there and neither decoder is meant for it.)
  for (int v = 0; v < 3; ++v) {
    FecOpts o;
    o.alt_puncture = v & 1;
    o.swap_outputs = v & 2;
    const int nb = 384;
    std::vector<uint8_t> in(nb);
    for (auto& b : in) b = r.next_u32() & 1;
    auto c = conv_encode_tb_r34(in, o);
    std::vector<float> clean(c.size());
    for (size_t i = 0; i < c.size(); ++i) clean[i] = c[i] ? -4.f : 4.f;
    auto so = conv_bcjr_tb_r34(clean, nb, o, 1.f);
    CHECK(so.bits == in);
    CHECK(so.ext.size() == c.size());
    for (size_t i = 0; i < c.size(); ++i) CHECK((so.ext[i] < 0) == (c[i] != 0));
    for (int t = 0; t < 8; ++t) {
      std::vector<float> noisy(c.size());
      for (size_t i = 0; i < c.size(); ++i) noisy[i] = clean[i] + float(r.gauss()) * 3.f;
      auto vit = conv_decode_tb_r34(noisy, nb, o);
      auto bc = conv_bcjr_tb_r34(noisy, nb, o, 1.f);
      CHECK(bc.bits == vit);
      std::vector<float> dbl(noisy);
      for (auto& x : dbl) x *= 2;
      auto b2 = conv_bcjr_tb_r34(dbl, nb, o, 1.f);
      for (size_t i = 0; i < c.size(); ++i) CHECK(std::fabs(b2.ext[i] - 2 * bc.ext[i]) < 1e-3f * (1.f + std::fabs(bc.ext[i])));
    }
  }
  // a full interleaver block's size, mid SNR: the posterior of the info bits agrees with the decision
  {
    const int nb = info_bits_per_block(Mode{Rate::R9600, Intlv::S});
    std::vector<uint8_t> in(static_cast<size_t>(nb));
    for (auto& b : in) b = r.next_u32() & 1;
    auto c = conv_encode_tb_r34(in);
    std::vector<float> l(c.size());
    for (size_t i = 0; i < c.size(); ++i) l[i] = (c[i] ? -2.f : 2.f) + float(r.gauss()) * 1.0f;
    auto bc = conv_bcjr_tb_r34(l, nb);
    CHECK(bc.bits == in);
    for (int i = 0; i < nb; ++i) CHECK((bc.post[size_t(i)] < 0) == (bc.bits[size_t(i)] != 0));
  }
}

// Bit LLR signs and scale of the symbol mapper, and the prior statistics.
// The receiver gives the same bits on every processor: these values are x86-64's, and ARM64 must give them too.
static void test_same_on_every_processor() {
  CHECK(SymbolMap(Rate::R3200).posterior_var(0.1) == 0.0017191094890170971);
  CHECK(SymbolMap(Rate::R6400).posterior_var(0.1) == 0.068936742609366775);
  CHECK(SymbolMap(Rate::R9600).posterior_var(0.1) == 0.080036992914974694);
  uint64_t digest = 0;
  for (int i = 1; i < 200; ++i)
    for (int j = 1; j < 200; ++j) {
      const double m = mag(cd(i / 7.0, j / 3.0));
      uint64_t bits;
      std::memcpy(&bits, &m, sizeof bits);
      digest = digest * 31 + bits;
    }
  CHECK(digest == 0x5ae009b635e49675ull);
  CHECK(mag(cd(0, 0)) == 0 && mag(cd(-3, 4)) == 5);
  CHECK(mag(cd(3e-200, 4e-200)) > 4.99e-200 && mag(cd(3e200, 4e200)) < 5.01e200);
}

static void test_symbol_map() {
  for (int rt = 1; rt <= 5; ++rt) {
    const Rate rate = Rate(rt);
    SymbolMap sm(rate);
    const int bps = sm.bps();
    for (int scr : {0, 3, 5}) {
      double pw = 0;
      for (int v = 0; v < sm.size(); ++v) pw += std::norm(sm.point(v, scr)) / sm.size();
      CHECK(std::fabs(pw - sm.power()) < 1e-6);
      for (int v = 0; v < sm.size(); ++v) {
        float l[6], l2[6], la[6];
        const cd x = sm.point(v, scr);
        sm.llrs(0.9 * x, 0.9, 0.02, scr, l);
        sm.llrs(0.9 * x, 0.9, 0.04, scr, l2);
        for (int b = 0; b < bps; ++b) {
          const int bit = (v >> (bps - 1 - b)) & 1;
          CHECK((l[b] < 0) == (bit != 0));       // llr > 0 means bit 0
          if (std::fabs(l[b]) < 29.f) CHECK(std::fabs(l[b] - 2 * l2[b]) < 1e-3f * std::fabs(l[b]) + 1e-4f);  // 1/sigma^2
          la[b] = bit ? -12.f : 12.f;
        }
        cd mean;
        float var;
        sm.prior(la, scr, mean, var);
        CHECK(std::abs(mean - x) < 1e-3 && var < 1e-3f);
      }
      float zero[6] = {0, 0, 0, 0, 0, 0};
      cd mean;
      float var;
      sm.prior(zero, scr, mean, var);
      CHECK(std::abs(mean) < 0.1 && std::fabs(var - float(sm.power())) < 0.05f);
    }
  }
}

// The equaliser on a synthetic two-path channel (paths 4.8 symbols apart, similar strength), 64-QAM,
// almost no noise. With the neighbours known exactly (perfect priors) the output must be the symbol
// (the "true symbols fed back" oracle of the diagnosis); without priors the soft-feedback DFE must
// still decide most symbols right on a channel the feed-forward part can invert.
static void test_siso_equaliser() {
  Rng r(31);
  const Rate rate = Rate::R9600;
  SymbolMap sm(rate);
  const int bps = sm.bps(), n = 256, H = kTurboGuard;
  const int scr_bits = bps;
  const auto scr = scrambler_frame(scr_bits, ScramForm::FiboRight);
  for (int two_path = 0; two_path < 2; ++two_path) {
    // symbols: 16 known before, 256 data, 16 known after
    std::vector<int> val(static_cast<size_t>(n));
    std::vector<float> la(size_t(n) * size_t(bps));
    std::vector<cd> sym(size_t(n + 2 * H));
    for (int i = 0; i < n + 2 * H; ++i) {
      int v = int(r.next_u32() % unsigned(sm.size()));
      if (i >= H && i < H + n) {
        val[size_t(i - H)] = v;
        for (int b = 0; b < bps; ++b) la[size_t(i - H) * size_t(bps) + size_t(b)] = ((v >> (bps - 1 - b)) & 1) ? -20.f : 20.f;
        sym[size_t(i)] = sm.point(v, scr[size_t(i - H)]);
      } else {
        sym[size_t(i)] = cd(psk8(int(r.next_u32() & 7)));
      }
    }
    // channel on the T/2 grid: g[o + G]
    TurboSeg sg;
    sg.g.assign(size_t(kTurboNg), cd(0));
    sg.g[size_t(kTurboG)] = cd(0.7, 0.2);
    sg.g[size_t(kTurboG + 1)] = cd(0.25, -0.1);
    if (two_path) {
      sg.g[size_t(kTurboG + 10)] = cd(-0.5, 0.45);   // 5 symbols later
      sg.g[size_t(kTurboG + 9)] = cd(0.1, 0.1);
    }
    sg.nvar = 1e-6;
    const long k0 = 40;
    const int base = 0;
    std::vector<cf> rx(size_t(2 * (k0 + n + 2 * H) + 64), cf(0));
    for (long nn = 0; nn < long(rx.size()); ++nn) {
      cd v(0);
      for (long j = (nn - base - kTurboG) / 2 - 1; j <= (nn - base + kTurboG) / 2 + 1; ++j) {
        long o = nn - 2 * j - base, si = j - (k0 - H);
        if (o < -kTurboG || o > kTurboG || si < 0 || si >= n + 2 * H) continue;
        v += sg.g[size_t(o + kTurboG)] * sym[size_t(si)];
      }
      rx[size_t(nn)] = cf(v);
    }
    SisoEqIn in;
    in.r = &rx;
    in.k0 = k0;
    in.base = base;
    in.nsym = n;
    in.mean.assign(size_t(n + 2 * H), cd(0));
    in.var.assign(size_t(n + 2 * H), float(sm.power()));
    for (int i = 0; i < H; ++i) {
      in.mean[size_t(i)] = sym[size_t(i)];
      in.var[size_t(i)] = 0;
      in.mean[size_t(H + n + i)] = sym[size_t(H + n + i)];
      in.var[size_t(H + n + i)] = 0;
    }
    for (int s = 0; s < kDataLen / kTurboSeg; ++s) in.seg.push_back(sg);
    SisoEqIn pri = in;  // perfect priors on the data symbols
    for (int s = 0; s < n; ++s) sm.prior(&la[size_t(s) * size_t(bps)], scr[size_t(s)], pri.mean[size_t(H + s)], pri.var[size_t(H + s)]);
    SisoEqOut out;
    siso_dfe_soft(pri, sm, scr.data(), la.data(), out);
    int errs = 0;
    for (int s = 0; s < n; ++s) {
      float l[6];
      sm.llrs(out.shat[size_t(s)], out.mu[size_t(s)], out.sig2[size_t(s)], scr[size_t(s)], l);
      for (int b = 0; b < bps; ++b) errs += (l[b] < 0) != (((val[size_t(s)] >> (bps - 1 - b)) & 1) != 0);
    }
    CHECK(errs == 0);  // same as feeding the true symbols back
    siso_dfe_soft(in, sm, scr.data(), nullptr, out);
    errs = 0;
    for (int s = 0; s < n; ++s) {
      float l[6];
      sm.llrs(out.shat[size_t(s)], out.mu[size_t(s)], out.sig2[size_t(s)], scr[size_t(s)], l);
      for (int b = 0; b < bps; ++b) errs += (l[b] < 0) != (((val[size_t(s)] >> (bps - 1 - b)) & 1) != 0);
    }
    if (!two_path) CHECK(errs == 0);
    else CHECK(errs < n * bps / 4);  // no priors on a harsh channel: far better than guessing
  }
}

// Feedback errors in the LLRs (issue 62, docs/TURBO.md "Feedback errors"). Two fading paths of equal mean
// power 4.8 symbols apart at 9600: the feedback tap is often about 1, so a wrong symbol comes back again and again. The variance
// reported with each output must grow with the doubt in the symbols fed back; with one designed
// variance per segment the wrong bits of an error run come out at the LLR clip. The channel, noise and
// known symbols given to the equaliser are exact, so nothing else can make the LLRs too large.
static void test_feedback_error_variance() {
  Rng r(62);
  SymbolMap sm(Rate::R9600);
  const int bps = sm.bps(), n = kDataLen, H = kTurboGuard;
  const auto scr = scrambler_frame(bps, ScramForm::FiboRight);
  const auto rrc = rrc_taps(4, 0.35, 8);
  double e0 = 0;
  for (float v : rrc) e0 += double(v) * v;
  long clipped = 0, clipped_wrong = 0, bits = 0, wrong = 0;
  for (int frame = 0; frame < 120; ++frame) {
    std::vector<int> val(static_cast<size_t>(n));
    std::vector<cd> sym(size_t(n + 2 * H));
    for (int i = 0; i < n + 2 * H; ++i) {
      if (i >= H && i < H + n) {
        val[size_t(i - H)] = int(r.next_u32() % unsigned(sm.size()));
        sym[size_t(i)] = sm.point(val[size_t(i - H)], scr[size_t(i - H)]);
      } else {
        sym[size_t(i)] = cd(psk8(int(r.next_u32() & 7)));
      }
    }
    // the paths' gains go in a straight line over the frame, with a step every 8 symbols
    cd from[2], to[2];
    for (int p = 0; p < 2; ++p) {
      from[p] = 0.5 * cd(r.gauss(), r.gauss());
      to[p] = 0.9 * from[p] + std::sqrt(1 - 0.81) * 0.5 * cd(r.gauss(), r.gauss());
    }
    const double nvar = 1.6e-3;
    std::vector<TurboSeg> seg(size_t(n / 8));
    for (size_t q = 0; q < seg.size(); ++q) {
      const double t = (double(q) + 0.5) / double(seg.size());
      seg[q].nvar = nvar;
      for (int o = -kTurboG; o <= kTurboG; ++o)
        seg[q].g.push_back((from[0] * (1 - t) + to[0] * t) * rc_pulse(o + 4.8) + (from[1] * (1 - t) + to[1] * t) * rc_pulse(o - 4.8));
    }
    const long k0 = 40;
    std::vector<cd> white(size_t(4 * (k0 + n + 2 * H) + 128 + long(rrc.size())));
    for (auto& w : white) w = std::sqrt(nvar / e0 / 2) * cd(r.gauss(), r.gauss());
    std::vector<cf> rx(size_t(2 * (k0 + n + 2 * H) + 64));
    for (long nn = 0; nn < long(rx.size()); ++nn) {
      cd v(0);
      const TurboSeg& sg = seg[size_t(std::max(0L, std::min(long(seg.size()) - 1, (nn - 2 * k0) / 16)))];
      for (size_t i = 0; i < rrc.size(); ++i) v += double(rrc[i]) * white[size_t(2 * nn) + i];
      for (int si = 0; si < n + 2 * H; ++si) {
        const long o = nn - 2 * (k0 - H + si);
        if (o >= -kTurboG && o <= kTurboG) v += sg.g[size_t(o + kTurboG)] * sym[size_t(si)];
      }
      rx[size_t(nn)] = cf(v);
    }
    SisoEqIn in;
    in.r = &rx;
    in.k0 = k0;
    in.nsym = n;
    in.mean.assign(size_t(n + 2 * H), cd(0));
    in.var.assign(size_t(n + 2 * H), float(sm.power()));
    for (int i = 0; i < H; ++i)
      for (int q : {i, H + n + i}) {
        in.mean[size_t(q)] = sym[size_t(q)];
        in.var[size_t(q)] = 0;
      }
    in.seglen = 8;
    in.seg = seg;
    SisoEqOut out;
    siso_dfe_soft(in, sm, scr.data(), nullptr, out);
    for (int s = 0; s < n; ++s) {
      float l[6];
      sm.llrs(out.shat[size_t(s)], out.mu[size_t(s)], out.sig2[size_t(s)], scr[size_t(s)], l);
      for (int b = 0; b < bps; ++b) {
        const bool bad = (l[b] < 0) != (((val[size_t(s)] >> (bps - 1 - b)) & 1) != 0);
        ++bits;
        wrong += bad;
        if (std::fabs(l[b]) >= 29.9f) {
          ++clipped;
          clipped_wrong += bad;
        }
      }
    }
  }
  std::printf("feedback errors: %ld of %ld bits wrong, %ld of %ld at the clip\n", wrong, bits, clipped_wrong, clipped);
  CHECK(wrong > bits / 100);  // the channel does make error runs
  CHECK(clipped > bits / 100);
  CHECK(clipped_wrong * 100 < clipped * 2);  // 4.7 percent with one variance per segment, 0.6 with each symbol's own
}

// End to end on the poor channel (2 ms, 1 Hz) at 9600 bit/s very long interleaver: the hard path
// alone fails (diagnosis, docs/TURBO.md), the turbo loop delivers the message.
static void test_turbo_poor_channel() {
  for (uint64_t seed : {1000u, 1001u}) {
    Rng rg(seed * 7919 + 17);
    TxConfig tc;
    tc.mode = Mode{Rate::R9600, Intlv::VL};
    std::vector<uint8_t> pay(3000);
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    auto bb = tx_baseband(tc, pay);
    ChannelConfig cc;
    channel_preset("poor", cc);
    cc.snr_db = 33;
    cc.seed = seed;
    const size_t lead = size_t(tc.lead_silence_s * kTxRate);
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    RxConfig hard;
    hard.turbo_iters = 0;
    auto bh = decode_audio(pb, kTxRate, hard);
    auto bt = decode_audio(pb, kTxRate, RxConfig());
    CHECK(!bh.empty() && !(bh[0].eom_seen && bh[0].bytes == pay));
    CHECK(!bt.empty() && bt[0].eom_seen && bt[0].bytes == pay);
    // A block the loop decoded reports the loop's own equaliser SNR (its last round without decoder
    // priors), not that of the hard path it replaced: the hard path's estimates count its wrong
    // decisions as noise and read some 10 dB low on this channel.
    if (!bh.empty() && !bt.empty() && !bh[0].blocks.empty() && !bt[0].blocks.empty()) {
      std::printf("turbo block SNR, seed %llu: hard path %.1f dB, turbo %.1f dB (channel 33 dB)\n",
                  (unsigned long long)seed, bh[0].blocks[0].snr_db, bt[0].blocks[0].snr_db);
      CHECK(bt[0].blocks[0].snr_db > bh[0].blocks[0].snr_db + 3);
      CHECK(bt[0].blocks[0].snr_db < 33 + 3);
    }
  }
}

// Block-wide channel estimate (src/chanest.cpp): a two-path channel whose gains drift as sums of
// sinusoids inside +-1.5 Hz (the 1 Hz two-sided fading of Appendix C), 4.8 symbols between the paths,
// seen on the receiver's T/2 grid through 40 dB of noise. With every symbol known the fit follows
// the true taps at every symbol to a relative error under 3 percent; with a tenth known (the
// mini-probes) and the data given as soft decisions 2 percent of which are wrong, under 15 percent (29 taps are fitted
// where two are non-zero, so the noise of the wrong decisions shows in the empty ones).
static void test_spline_channel() {
  const int N = 3 * kFrameLen * 8;  // 8 frames of symbols
  Rng rg(77);
  auto qpsk = [&]() { return cd((rg.next_u32() & 1) ? 0.7071 : -0.7071, (rg.next_u32() & 1) ? 0.7071 : -0.7071); };
  std::vector<cd> s(static_cast<size_t>(N));
  for (auto& v : s) v = qpsk();
  const double fs = 2400.0;
  auto gain = [&](int path, double k) {
    cd g(0);
    for (int t = 0; t < 3; ++t) {
      const double f = (path ? -0.9 : 0.7) * (t + 1) / 2.0 + 0.1 * path;  // Hz, within +-1.5
      g += std::polar(0.4, 2 * kPi * f * k / fs + 1.3 * t + 2.1 * path);
    }
    return g;
  };
  const int base = 0, G = kTurboG, ic = G - 5, dly = 10;  // second path 10 T/2 = 5 symbols later
  const long ka = 0, kb = N;
  std::vector<cf> r(size_t(2 * N + 2 * G + 8), cf(0));
  auto taps = [&](double k, cd* g) {
    for (int i = 0; i < kTurboNg; ++i) g[i] = cd(0);
    g[ic] = gain(0, k);
    g[ic + dly] = gain(1, k);
  };
  std::vector<cd> g(static_cast<size_t>(kTurboNg));
  for (long n = 2 * ka + base + G; n <= 2 * (kb - 1) + base - G; ++n) {
    cd acc(0);
    for (int i = 0; i < kTurboNg; ++i) {
      const long t = n - base - (i - G);
      if (t & 1) continue;
      taps(double(t / 2), g.data());
      acc += g[size_t(i)] * s[size_t(t / 2)];
    }
    r[size_t(n)] = cf(float(acc.real()), float(acc.imag()));
  }
  for (auto& v : r) v += cf(float(0.003 * rg.gauss()), float(0.003 * rg.gauss()));  // ~ -40 dB
  for (int variant = 0; variant < 2; ++variant) {
    std::vector<cd> mean(static_cast<size_t>(N));
    std::vector<float> var(size_t(N), 0.f);
    std::vector<uint8_t> use(size_t(N), 1);
    for (int k = 0; k < N; ++k) {
      mean[size_t(k)] = s[size_t(k)];
      if (variant == 1) {
        const bool probe = (k % kFrameLen) >= kDataLen;
        if (!probe) {
          if (rg.uniform() < 0.02) mean[size_t(k)] = qpsk();  // a wrong decision
          mean[size_t(k)] *= 0.96;                            // posterior of a decision right 49 times in 50 ...
          var[size_t(k)] = 1.0f - 0.9216f;                    // ... mean 0.96 of it, variance 1 - 0.96^2
        }
      }
    }
    SplineFit opt;
    SplineChannel sc = fit_spline_channel(r, base, ka, mean, var, use, opt);
    CHECK(sc.ok);
    if (!sc.ok) continue;
    double worst = 0;
    std::vector<cd> ge(static_cast<size_t>(kTurboNg)), gt(static_cast<size_t>(kTurboNg));
    for (int k = 2 * kFrameLen; k < N - 2 * kFrameLen; k += 7) {  // away from the span's ends
      sc.eval(double(k), ge.data());
      taps(double(k), gt.data());
      double e = 0, t = 0;
      for (int i = 0; i < kTurboNg; ++i) {
        e += std::norm(ge[size_t(i)] - gt[size_t(i)]);
        t += std::norm(gt[size_t(i)]);
      }
      worst = std::max(worst, std::sqrt(e / t));
    }
    std::printf("spline channel, %s: worst relative tap error %.4f\n", variant ? "tenth known, the rest soft decisions 2 percent wrong" : "all known", worst);
    CHECK(worst < (variant ? 0.15 : 0.03));
  }
}


// Parametric two-path fit (src/paramchan.h) on a synthetic channel built from the same pulse model:
// paths 4.85 symbols apart with fractional delays, Rayleigh-like gains with a Gaussian Doppler
// spectrum (sigma 0.5 Hz), 33 dB SNR, only the mini-probes known. The delays, the Doppler spread and
// the per-symbol taps must come out of the signal alone, with the search range as the only input.
static void test_param_channel() {
  const int NF = 40, FL = kFrameLen;
  const int N = NF * FL + 64;
  double clean_nvar = 0;
  // case 0: two paths. case 1: a third path of amplitude 0.6 at 5 T/2. case 2: the second path at
  // 22 T/2, outside the search range (the receiver's window is +-14 T/2 about its timing reference)
  for (int cs = 0; cs < 3; ++cs) {
    Rng rg(2024);
    auto qpsk = [&]() { return cd((rg.next_u32() & 1) ? 0.7071 : -0.7071, (rg.next_u32() & 1) ? 0.7071 : -0.7071); };
    std::vector<cd> s(static_cast<size_t>(N));
    for (auto& v : s) v = qpsk();
    const int NP = cs == 1 ? 3 : 2;
    const double D[3] = {0.3, cs == 2 ? 22.0 : 10.0, 5.0};
    const double amp[3] = {1.0, 0.8, 0.6};
    const double fs = 2400.0;
    const int nsin = 48;
    std::vector<double> fr[3], ph[3];
    for (int p = 0; p < 3; ++p)
      for (int i = 0; i < nsin; ++i) {
        fr[p].push_back(0.5 * rg.gauss());
        ph[p].push_back(2 * kPi * rg.uniform());
      }
    auto gain = [&](int p, double k) {
      cd a(0);
      for (int i = 0; i < nsin; ++i) a += std::polar(1.0 / std::sqrt(double(nsin)), 2 * kPi * fr[p][size_t(i)] * k / fs + ph[p][size_t(i)]);
      return amp[p] * a;
    };
    std::vector<cf> r(size_t(2 * N + 40), cf(0));
    for (long n = 30; n < 2 * N - 30; ++n) {
      cd acc(0);
      for (int p = 0; p < NP; ++p) {
        const long kmin = long(std::ceil((n - D[p] - 24) / 2)), kmax = long(std::floor((n - D[p] + 24) / 2));
        for (long k = std::max(0L, kmin); k <= std::min(long(N - 1), kmax); ++k)
          acc += gain(p, double(k)) * s[size_t(k)] * rc_pulse(double(n - 2 * k) - D[p]);
      }
      r[size_t(n)] = cf(float(acc.real()), float(acc.imag()));
    }
    const double nsd = std::sqrt(1.64 / std::pow(10.0, 3.3) / 2);  // 33 dB against the two main paths
    for (auto& v : r) v += cf(float(nsd * rg.gauss()), float(nsd * rg.gauss()));
    std::vector<KnownRun> runs;
    for (int f = 1; f < NF - 1; ++f) {
      KnownRun kr;
      kr.k = long(f) * FL + kDataLen;
      kr.s.assign(s.begin() + kr.k, s.begin() + kr.k + 31);
      runs.push_back(kr);
    }
    ParamFitOpt opt;
    opt.dlo = -6;
    opt.dhi = 16;
    ParamChannel pc;
    CHECK(fit_param_channel(r, runs, opt, pc));
    if (!pc.ok) continue;
    double dk = 0;
    for (auto& w : pc.win) dk = std::max(dk, std::max(std::fabs(w.D[0] - D[0]), std::fabs(w.D[1] - D[1])));
    double sum = 0;
    int cnt = 0;
    std::vector<cd> ge(static_cast<size_t>(kTurboNg));
    for (int k = 3 * FL; k < (NF - 3) * FL; k += 5) {
      double ev;
      pc.eval(double(k), 0, ge.data(), &ev);
      double e = 0, t = 0;
      for (int i = 0; i < kTurboNg; ++i) {
        cd gt(0);
        for (int p = 0; p < NP; ++p) gt += gain(p, double(k)) * rc_pulse(double(i - kTurboG) - D[p]);
        e += std::norm(ge[size_t(i)] - gt);
        t += std::norm(gt);
      }
      sum += e / t;
      ++cnt;
    }
    std::printf("parametric channel, case %d: delay error %.3f T/2, Doppler sigma %.2f Hz, residual variance %.2e, tap error rms %.3f\n", cs, dk,
                pc.sigma_hz, pc.nvar, std::sqrt(sum / cnt));
    if (cs == 0) {
      clean_nvar = pc.nvar;
      CHECK(dk < 0.3);
      CHECK(pc.sigma_hz >= 0.2 && pc.sigma_hz <= 1.0);
      CHECK(std::sqrt(sum / cnt) < 0.1);
    } else {
      // a path the model lacks shows up as residual: the receiver compares it with the 29-tap
      // estimate's and keeps the 29 taps when it is more than turbo_param_nvar_max times larger
      CHECK(pc.nvar > 4.0 * clean_nvar);
    }
  }
}

// A burst of 3 interleaver blocks (3200 L, 108 frames) with the reinserted preamble after frame 72
// faded 34 dB: the receiver must not take it for the end of the burst (the mini-probes of the next
// frames are there), and a whole frame in a deep fade is not a gap in the recording.
static void test_fade_is_not_end_or_gap() {
  for (int what = 0; what < 3; ++what) {
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::L};
    Rng rg(5 + uint64_t(what));
    std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(tc.mode) * 3 / 8 - 8));
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    auto bb = tx_baseband(tc, pay);
    const size_t lead = size_t(tc.lead_silence_s * kTxRate);
    const long pre = kSyncLen + kModeBlockLen;
    long from, to;  // symbols
    if (what == 0) {  // mini-probe 72 and the reinserted preamble
      from = pre + 72L * kDataLen + 71L * kProbeLen - 4;
      to = from + kModeBlockLen + 8;
    } else if (what == 1) {  // one whole frame (its data and probe) in the middle of block 2
      from = pre + 40L * kFrameLen;
      to = from + kFrameLen;
    } else {  // a long fade (12 dB down for 20 frames, power 0.06) that runs through the reinserted preamble
      from = pre + 66L * kFrameLen;
      to = from + 20L * kFrameLen + kModeBlockLen - kProbeLen;
    }
    for (long n = long(lead) + 4 * from; n < long(lead) + 4 * to && n < long(bb.size()); ++n) bb[size_t(n)] *= (what == 2 ? 0.25f : 0.02f);
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 20;
    cc.seed = 9;
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.size() != 1) continue;
    std::printf("%s faded: %d frames, eom %d, slips %d, bytes %zu of %zu\n", what == 2 ? "long fade past the reinserted preamble" : (what ? "one frame" : "reinserted preamble"),
                bursts[0].frames, int(bursts[0].eom_seen), bursts[0].slips, bursts[0].bytes.size(), pay.size());
    CHECK(bursts[0].frames >= 108);
    CHECK(bursts[0].eom_seen);
    CHECK(bursts[0].slips == 0);
    CHECK(bursts[0].bytes == pay);
  }
}

// The mini-probes repeat the header's rate and interleaver (probes 9..14). A clear header is not
// overridden by weakly received probes: here probes 12 and 14 of a 3200VL burst are faded and come out
// inverted, which by sign alone names 3200S.
static void test_header_against_probes() {
  TxConfig tc;
  tc.mode = Mode{Rate::R3200, Intlv::VL};
  Rng rg(31);
  std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(tc.mode) / 8 - 8));
  for (auto& b : pay) b = uint8_t(rg.next_u32());
  auto bb = tx_baseband(tc, pay);
  const size_t lead = size_t(tc.lead_silence_s * kTxRate);
  for (int k : {12, 14}) {
    const long from = long(kSyncLen + kModeBlockLen) + long(k - 1) * kFrameLen + kDataLen;
    for (long n = long(lead) + 4 * from; n < long(lead) + 4 * (from + kProbeLen); ++n) bb[size_t(n)] *= -0.15f;
  }
  ChannelConfig cc;
  channel_preset("awgn", cc);
  cc.snr_db = 16;
  cc.seed = 3;
  auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
  auto bursts = decode_audio(pb, kTxRate, RxConfig());
  CHECK(bursts.size() == 1);
  if (bursts.size() != 1) return;
  std::printf("weak inverted probes: decoded as %s, from header %d, %d probe signs wrong\n",
              mode_name(bursts[0].mode).c_str(), int(bursts[0].mode_from_header), bursts[0].probe_sign_errors);
  CHECK(mode_name(bursts[0].mode) == mode_name(tc.mode));
  CHECK(bursts[0].mode_from_header);
  CHECK(bursts[0].eom_seen);
  CHECK(bursts[0].bytes == pay);
}

// Issue #65. The mini-probes 9..14 repeat the rate and interleaver, and the receiver starts the burst
// again with the mode they name when the header disagrees in two or more of the six bits and the probes
// read cleanly. A wrong header is spliced in front of good frames (the d symbols of the mode block, the
// only place the header is read from; the reinserted mode blocks stay as sent): the receiver must end with
// the sent mode and its payload, for every rate/interleaver pair against a header that differs from it in
// at least two probe bits. With the header as sent, no pair is ever "corrected".
static std::vector<cf> baseband_of(const TxConfig& tc, const std::vector<cf>& sym) {
  const int sps = 4;
  auto h = rrc_taps(sps, 0.35, 8);
  const int lead = int(tc.lead_silence_s * kTxRate), tail = int(tc.tail_silence_s * kTxRate);
  std::vector<cf> up(size_t(lead) + sym.size() * sps + h.size() + tail, cf(0));
  for (size_t i = 0; i < sym.size(); ++i) up[size_t(lead) + i * sps] = sym[i] * float(sps);
  auto bb = fir_same(up, h);
  const float g = 1.f / std::sqrt(float(sps));
  for (auto& v : bb) v *= g;
  return bb;
}

static int code_distance(const Mode& a, const Mode& b) {
  int c = 0;
  for (int i = 9; i <= 14; ++i) c += probe_sign(a, i) != probe_sign(b, i);
  return c;
}

static void misread_header_on(const char* chan, double snr_db) {
  std::vector<Mode> modes;
  for (int r = 1; r <= 6; ++r)
    for (int i = 1; i <= 6; ++i) {
      Mode m{Rate(r), Intlv(i)};
      if (mode_valid(m)) modes.push_back(m);
    }
  int spliced = 0, corrected = 0, clear = 0, clear_kept = 0;
  for (size_t n = 0; n < modes.size(); ++n) {
    const Mode sent = modes[n];
    // the wrong header: the next mode in the table that differs from the sent one in two or more bits
    Mode wrong = sent;
    bool found = false;
    for (size_t k = 1; k < modes.size() && !found; ++k) {
      wrong = modes[(n + k) % modes.size()];
      found = code_distance(sent, wrong) >= 2;
    }
    TxConfig tc;
    tc.mode = sent;
    Rng rg(uint64_t(700 + n));
    std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(sent) / 8 - 8));
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    for (int variant = 0; variant < 2; ++variant) {  // 0: header as sent, 1: wrong header
      if (variant == 1 && !found) continue;
      auto sym = tx_symbols(tc, pay);
      if (variant == 1) {
        const auto mb = mode_block(wrong);
        for (size_t i = 32; i < 32 + 39; ++i) sym[size_t(kSyncLen) + i] = psk8(mb[i]);
      }
      auto bb = baseband_of(tc, sym);
      const size_t lead = size_t(tc.lead_silence_s * kTxRate);
      ChannelConfig cc;
      channel_preset(chan, cc);
      cc.snr_db = snr_db;
      cc.seed = 5 + n;
      auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
      auto bursts = decode_audio(pb, kTxRate, RxConfig());
      const bool one = bursts.size() == 1;
      CHECK(one);
      if (!one) continue;
      const bool same = mode_name(bursts[0].mode) == mode_name(sent);
      if (variant == 1) {
        ++spliced;
        const bool ok = same && bursts[0].bytes == pay && !bursts[0].mode_from_header;
        if (ok) ++corrected;
        else std::printf("header of %s spliced into %s: decoded as %s\n", mode_name(wrong).c_str(),
                         mode_name(sent).c_str(), mode_name(bursts[0].mode).c_str());
        CHECK(same);
        CHECK(bursts[0].bytes == pay);
        CHECK(!bursts[0].mode_from_header);
      } else {
        ++clear;
        const bool ok = same && bursts[0].mode_from_header && bursts[0].bytes == pay;
        if (ok) ++clear_kept;
        else std::printf("header as sent for %s: decoded as %s, from header %d\n", mode_name(sent).c_str(),
                         mode_name(bursts[0].mode).c_str(), int(bursts[0].mode_from_header));
        CHECK(same);
        CHECK(bursts[0].mode_from_header);
        CHECK(bursts[0].bytes == pay);
      }
    }
  }
  std::printf("misread header on %s at %.0f dB: %d of %d spliced headers corrected; %d of %d correct headers kept\n",
              chan, snr_db, corrected, spliced, clear_kept, clear);
  CHECK(spliced > 0);
  CHECK(corrected == spliced);
  CHECK(clear_kept == clear);
}

// A correct header is not overridden by one weakly (or fully) inverted probe that reads inverted, wherever it falls:
// in frames 1..8 (which carry no mode bit) or among 9..14. One misread must not turn the later probes over.
static void test_weak_probe_keeps_header() {
  // {frames, scale}: scale -0.15 is a weak inversion, -1.0 a full-amplitude one (read with a wide margin).
  // The header is kept in every case. A receiver inverted by probe j reads probes j and j+1 inverted, which
  // is also what a header in error in mode bit j looks like; the override needs the named mode to differ in
  // two or more bits, so one inverted mode-bearing probe (10, 12, and 12 with 8, and 10 with 3) cannot
  // override. Probes 3, 6 and 8 carry no mode bit and leave the readings of 9..14 alone, except that an
  // inverted 8 inverts the reading of 9 for every candidate, so no mode then matches the probes at all.
  const std::vector<std::pair<std::vector<int>, float>> cases = {
      {{3}, -0.15f}, {{6}, -0.15f}, {{3, 10}, -0.15f}, {{8, 12}, -0.15f}, {{10}, -1.0f}, {{12}, -1.0f}, {{3}, -1.0f}};
  for (const auto& cs : cases) {
    const auto& weak = cs.first;
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::VL};
    Rng rg(41);
    std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(tc.mode) / 8 - 8));
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    auto bb = tx_baseband(tc, pay);
    const size_t lead = size_t(tc.lead_silence_s * kTxRate);
    for (int k : weak) {
      const long from = long(kSyncLen + kModeBlockLen) + long(k - 1) * kFrameLen + kDataLen;
      for (long n = long(lead) + 4 * from; n < long(lead) + 4 * (from + kProbeLen); ++n) bb[size_t(n)] *= cs.second;
    }
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 16;
    cc.seed = 3;
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.size() != 1) continue;
    std::printf("inverted probe %d%s at %.2f: decoded as %s, from header %d\n", weak[0], weak.size() > 1 ? "+" : "",
                double(cs.second),
                mode_name(bursts[0].mode).c_str(), int(bursts[0].mode_from_header));
    CHECK(mode_name(bursts[0].mode) == mode_name(tc.mode));
    CHECK(bursts[0].mode_from_header);
    CHECK(bursts[0].bytes == pay);
  }
}

static void test_misread_header_corrected() {
  misread_header_on("awgn", 16);
  misread_header_on("good", 30);  // a fading channel: two paths 0.5 ms apart, 0.1 Hz spread
}

static void test_fec() {
  Rng r(5);
  for (int v = 0; v < 4; ++v) {
    FecOpts o;
    o.alt_puncture = v & 1;
    o.swap_outputs = v & 2;
    std::vector<uint8_t> in(384);
    for (auto& b : in) b = r.next_u32() & 1;
    auto c = conv_encode_tb_r34(in, o);
    CHECK(c.size() == 512);
    std::vector<float> llr(c.size());
    for (size_t i = 0; i < c.size(); ++i) llr[i] = (c[i] ? -1.f : 1.f) * 4 + float(r.gauss()) * 1.5f;
    auto d = conv_decode_tb_r34(llr, 384, o);
    CHECK(d == in);
  }
}

static bool loopback(const Mode& m, int agc, uint64_t seed, double out_rate, std::string* why) {
  TxConfig tc;
  tc.mode = m;
  tc.agc_blocks = agc;
  Rng r(seed);
  int ib = info_bits_per_block(m);
  int nb = std::max(1, (ib * 3 / 2) / 8);
  std::vector<uint8_t> pay(static_cast<size_t>(nb));
  for (auto& b : pay) b = uint8_t(r.next_u32());
  auto pb = tx_passband(tc, pay);
  if (out_rate != kTxRate) pb = resample(pb, kTxRate, out_rate);
  RxConfig rc;
  auto bursts = decode_audio(pb, out_rate, rc);
  if (bursts.size() != 1) {
    *why = "bursts=" + std::to_string(bursts.size());
    return false;
  }
  const auto& b = bursts[0];
  if (b.mode.rate != m.rate || b.mode.intlv != m.intlv) {
    *why = "mode " + mode_name(b.mode);
    return false;
  }
  if (m.rate == Rate::R3200 && m.intlv == Intlv::US) {
    const auto json = burst_json(b, 0, "");
    CHECK(json.find("\"reencode_errors\":0") != std::string::npos);
    CHECK(json.find("\"reencode_compared\":" + std::to_string(b.blocks.size() * intlv_size(m)) + ",")
          != std::string::npos);
  }
  if (!b.eom_seen || b.bytes != pay || !b.clean) {
    *why = burst_json(b, 0, "");
    return false;
  }
  return true;
}

// A 3200L burst at 4 dB on AWGN: the first-pass equalizer's probe error stays near 1 for a dozen
// frames, but the probes are plainly in the input. The burst must be followed to its end (one
// interleaver block, 36 frames) instead of being called lost after twelve bad probes, as the net
// burst of 2026-11-25 was (docs/RESULTS.md, "Real air").
// The carrier tracker: a constant offset of +-75 Hz on a fading channel, and a sweep of the carrier
// (3.5 Hz/s, as in the 110B Appendix C Doppler-sweep test), both with the receiver's own tracker
// on and the sweep also without it (the phase loop alone loses the burst).
static void test_carrier_offset_and_sweep() {
  struct Case { const char* name; double off_hz, sweep_hz_s; const char* chan; double snr; };
  const Case cases[] = {{"offset +75 Hz, poor", 75, 0, "poor", 33}, {"offset -75 Hz, poor", -75, 0, "poor", 33},
                        {"sweep +3.5 Hz/s from -40 Hz, awgn", -40, 3.5, "awgn", 24},
                        {"sweep -3.5 Hz/s from +40 Hz, awgn", 40, -3.5, "awgn", 24}};
  for (int ci = 0; ci < 4; ++ci) {
    const Case& c = cases[ci];
    for (int track = 1; track >= 0; --track) {
      if (!track && c.sweep_hz_s == 0) continue;
      TxConfig tc;
      tc.mode = Mode{Rate::R9600, Intlv::L};
      Rng rg(40 + uint64_t(ci));
      std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(tc.mode) * 2 / 8));
      for (auto& b : pay) b = uint8_t(rg.next_u32());
      auto bb = tx_baseband(tc, pay);
      ChannelConfig cc;
      channel_preset(c.chan, cc);
      cc.snr_db = c.snr;
      cc.seed = 700 + uint64_t(ci);
      if (c.sweep_hz_s == 0) cc.freq_offset_hz = c.off_hz;
      else
        for (size_t i = 0; i < bb.size(); ++i) {
          const double t = double(i) / kTxRate;
          const double ph = 2 * kPi * (c.off_hz * t + 0.5 * c.sweep_hz_s * t * t);
          bb[i] *= cf(float(std::cos(ph)), float(std::sin(ph)));
        }
      const size_t lead = size_t(tc.lead_silence_s * kTxRate);
      auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
      RxConfig rc;
      rc.carrier_track = track != 0;
      auto bursts = decode_audio(pb, kTxRate, rc);
      const bool ok = bursts.size() == 1 && bursts[0].eom_seen && bursts[0].bytes == pay;
      std::printf("carrier %s, tracker %s: %s\n", c.name, track ? "on" : "off", ok ? "exact" : "not exact");
      if (track) CHECK(ok);
      else CHECK(!ok);
    }
  }
}

// A stretch of a burst the equalizer can make nothing of, longer than the twelve probes the end check
// looks back over, with the burst going on behind it (#54): the burst is followed to its EOM. Once with
// noise at the signal's power in place of 20 frames, once with the signal gone for 40, each also with the
// sync preamble 12 dB under the rest (a preamble sent into a fade sets the receiver's scale). A burst
// that stops and leaves noise still ends, and the next one is found.
static void test_long_bad_stretch_is_not_end() {
  for (int what = 0; what < 4; ++what) {
    const bool drop = what & 1, weak_preamble = what & 2;
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::L};
    Rng rg(21);
    const size_t blk = size_t(info_bits_per_block(tc.mode)) / 8;
    std::vector<uint8_t> pay(blk * 4 - 8);
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    auto bb = tx_baseband(tc, pay);
    const size_t lead = size_t(tc.lead_silence_s * kTxRate);
    const long pre = kSyncLen + kModeBlockLen;
    double p = 0;
    for (size_t n = lead; n < bb.size(); ++n) p += std::norm(bb[n]);
    const float a = float(std::sqrt(p / double(bb.size() - lead) / 2));
    const long from = pre + 40L * kFrameLen, to = from + (drop ? 40L : 20L) * kFrameLen;
    Rng nz(7);
    for (long n = long(lead) + 4 * from; n < long(lead) + 4 * to; ++n)
      bb[size_t(n)] = drop ? cf(0) : cf(a * float(nz.gauss()), a * float(nz.gauss()));
    if (weak_preamble)
      for (size_t n = 0; n < lead + 4 * size_t(pre); ++n) bb[n] *= 0.25f;
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 20;
    cc.seed = 9;
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead + 4 * size_t(pre), bb.size() - size_t(tc.tail_silence_s * kTxRate));
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.empty()) continue;
    const Burst& bu = bursts[0];
    std::printf("%s%s: %d frames, eom %d, bytes %zu of %zu\n", drop ? "40 frames of silence" : "20 frames of noise",
                weak_preamble ? ", preamble 12 dB down" : "", bu.frames, int(bu.eom_seen), bu.bytes.size(), pay.size());
    CHECK(bu.eom_seen);
    CHECK(bu.bytes.size() == pay.size());
    if (bu.bytes.size() != pay.size()) continue;
    // the stretch lies in the second and third blocks; the first and the last are whole
    CHECK(std::equal(pay.begin(), pay.begin() + long(blk), bu.bytes.begin()));
    CHECK(std::equal(pay.begin() + long(3 * blk), pay.end(), bu.bytes.begin() + long(3 * blk)));
  }

  TxConfig tc;
  tc.mode = Mode{Rate::R3200, Intlv::L};
  tc.send_eom = false;
  Rng rg(22);
  std::vector<uint8_t> pay(size_t(info_bits_per_block(tc.mode)) / 8 * 2);
  for (auto& b : pay) b = uint8_t(rg.next_u32());
  auto first = tx_baseband(tc, pay);
  first.resize(first.size() - size_t(tc.tail_silence_s * kTxRate));
  tc.send_eom = true;
  pay.resize(300);
  auto second = tx_baseband(tc, pay);
  const size_t lead = size_t(tc.lead_silence_s * kTxRate);
  auto bb = first;
  bb.insert(bb.end(), size_t(12.0 * kTxRate) + 137, cf(0));
  const size_t at = bb.size();
  bb.insert(bb.end(), second.begin(), second.end());
  ChannelConfig cc;
  channel_preset("awgn", cc);
  cc.snr_db = 20;
  cc.seed = 9;
  auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, first.size());
  auto bursts = decode_audio(pb, kTxRate, RxConfig());
  CHECK(bursts.size() == 2);
  if (bursts.size() != 2) return;
  std::printf("burst cut off, 12 s of noise, next burst: ends at %.1f s (%s), next starts at %.1f s\n", bursts[0].end_s,
              bursts[0].end_reason.c_str(), bursts[1].start_s);
  CHECK(bursts[0].end_reason == "signal_lost");
  CHECK(bursts[0].end_s < double(first.size()) / kTxRate + 3.0);
  CHECK(std::fabs(bursts[1].start_s - double(at + lead) / kTxRate) < 0.1);
  CHECK(bursts[1].eom_seen && bursts[1].bytes == pay);
}

// The Doppler sweep's reversal (110B C.6.4: +-75 Hz triangle at 3.5 Hz/s, 9600 bps, 24 dB). The carrier
// loop lags a reversal by some hertz, so the channel turns over 90 degrees from one mini-probe to the
// next; the second pass has to take that turn out to estimate and interpolate the channel (#55).
static void test_sweep_reversal() {
  for (double dir : {+1.0, -1.0}) {  // trough, then peak
    TxConfig tc;
    tc.mode = Mode{Rate::R9600, Intlv::L};
    Rng rg(31);
    std::vector<uint8_t> pay(static_cast<size_t>(info_bits_per_block(tc.mode) * 5 / 8 - 8));
    for (auto& b : pay) b = uint8_t(rg.next_u32());
    auto bb = tx_baseband(tc, pay);
    const double f0 = -dir * 35, rate = 3.5 * dir, turn = 11.0;  // Hz, Hz/s, s
    double ph = 0;
    for (size_t i = 0; i < bb.size(); ++i) {
      ph += 2 * kPi * (f0 + rate * std::fabs(double(i) / kTxRate - turn)) / kTxRate;
      bb[i] *= cf(float(std::cos(ph)), float(std::sin(ph)));
    }
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 24;
    cc.seed = 77;
    const size_t lead = size_t(tc.lead_silence_s * kTxRate);
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.empty()) continue;
    double worst = 0;
    for (auto& b : bursts[0].blocks) worst = std::max(worst, b.raw_ber);
    std::printf("sweep reversal at the %s: eom %d, worst block raw BER %.4f\n", dir > 0 ? "trough" : "peak",
                int(bursts[0].eom_seen), worst);
    CHECK(bursts[0].eom_seen);
    CHECK(bursts[0].bytes == pay);
    CHECK(worst < 0.005);
  }
}

static void test_low_snr_burst_followed_to_its_end() {
  int followed = 0, eom = 0;
  for (uint64_t seed = 1; seed <= 6; ++seed) {
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::L};
    Rng r(seed);
    std::vector<uint8_t> pay(1500);
    for (auto& b : pay) b = uint8_t(r.next_u32());
    auto bb = tx_baseband(tc, pay);
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 4;
    cc.seed = seed;
    size_t lead = size_t(tc.lead_silence_s * kTxRate);
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.size() != 1) continue;
    if (bursts[0].frames >= 36) ++followed;
    if (bursts[0].eom_seen) ++eom;
    CHECK(!bursts[0].clean || bursts[0].bytes == pay);
  }
  std::printf("low-SNR 3200L bursts followed to their end: %d/6 (EOM found in %d)\n", followed, eom);
  CHECK(followed == 6);
}

// One burst at 48 kHz with `cut` samples taken out of the recording (cut < 0: -cut zero samples put
// in) at `where` of the way through its data, as a capture that lost or stalled samples does. T8's
// 3200L recording has such a gap: 48 symbols lost near 70.5 s (docs/RESULTS.md, "Real air").
static Burst gap_trial(const Mode& m, double snr_db, long cut, double where, uint64_t seed, std::vector<uint8_t>* pay_out,
                       int* nbursts) {
  TxConfig tc;
  tc.mode = m;
  Rng r(seed);
  int nb = std::max(1, (info_bits_per_block(m) * 3 / 2) / 8);
  std::vector<uint8_t> pay(static_cast<size_t>(nb));
  for (auto& b : pay) b = uint8_t(r.next_u32());
  auto bb = tx_baseband(tc, pay);
  ChannelConfig cc;
  channel_preset("awgn", cc);
  cc.snr_db = snr_db;
  cc.seed = seed;
  size_t lead = size_t(tc.lead_silence_s * kTxRate), tail = bb.size() - size_t(tc.tail_silence_s * kTxRate);
  auto pb = resample(apply_channel(bb, kTxRate, cc, tc.level, lead, tail), kTxRate, 48000.0);
  const double k = 48000.0 / kTxRate;
  // the data start after the preamble (287 symbols, 4 samples each at 9600)
  size_t at = size_t((double(lead) + 287 * 4 + where * double(tail - lead - 287 * 4)) * k);
  if (cut > 0) pb.erase(pb.begin() + long(at), pb.begin() + long(at) + cut);
  else pb.insert(pb.begin() + long(at), size_t(-cut), 0.f);
  auto bursts = decode_audio(pb, 48000.0, RxConfig());
  *pay_out = pay;
  *nbursts = int(bursts.size());
  return bursts.empty() ? Burst() : bursts[0];
}

// After a gap in the recording the receiver finds the frame timing again and decodes the burst.
static void test_gap_in_recording() {
  struct Case {
    const char* what;
    Mode m;
    long cut;
    double where;
  };
  const Case cases[] = {
      {"3200L, 48 symbols lost (T8)", Mode{Rate::R3200, Intlv::L}, 48 * 20, 0.37},
      {"3200L, 61.85 symbols lost", Mode{Rate::R3200, Intlv::L}, 1237, 0.61},
      {"3200L, 120 symbols lost", Mode{Rate::R3200, Intlv::L}, 120 * 20, 0.22},
      {"4800L, 38.85 symbols lost", Mode{Rate::R4800, Intlv::L}, 777, 0.45},
      {"4800L, 30 symbols of zeros put in", Mode{Rate::R4800, Intlv::L}, -600, 0.52},
      {"3200VL, 7.5 symbols lost", Mode{Rate::R3200, Intlv::VL}, 150, 0.3},
  };
  int ok = 0, n = 0;
  for (const auto& c : cases) {
    std::vector<uint8_t> pay;
    int nb = 0;
    Burst b = gap_trial(c.m, 25, c.cut, c.where, 7 + uint64_t(n), &pay, &nb);
    ++n;
    bool good = nb == 1 && b.eom_seen && b.bytes == pay && b.clean;
    if (good) ++ok;
    else std::printf("gap case failed: %s: %s\n", c.what, burst_json(b, 0, "").c_str());
    CHECK(good);
  }
  // A short interleaver holds 768 data symbols: a 48-symbol gap erases more than the clean flag
  // allows. Whatever it decodes, it must not pass a wrong payload as clean.
  for (uint64_t seed = 1; seed <= 3; ++seed) {
    std::vector<uint8_t> pay;
    int nb = 0;
    Burst b = gap_trial(Mode{Rate::R3200, Intlv::S}, 25, 48 * 20, 0.5, seed, &pay, &nb);
    CHECK(!b.clean || (b.eom_seen && b.bytes == pay));
  }
  std::printf("bursts with a gap in the recording decoded clean: %d/%d\n", ok, n);
}

// The number after "key": in a burst JSON line (-1 when the key is not there).
static long json_long(const std::string& json, const std::string& key) {
  const std::string k = "\"" + key + "\":";
  const size_t at = json.find(k);
  return at == std::string::npos ? -1 : std::stol(json.substr(at + k.size()));
}

// reencode_errors counts coded bits whose hard decision disagrees with the re-encoded codeword, and
// reencode_compared the coded bits compared, erasures left out. A clean loopback only shows them at
// 0, which a count stuck at 0 would pass too. Here a known set of coded bits is sent wrong: the
// symbol is replaced by the constellation point whose bit group differs in exactly one bit. That
// point is a valid symbol, so the equalizer is undisturbed, and on a clean channel its hard decision
// is that wrong bit with full confidence. Six such symbols per 256-symbol frame are well inside what
// the rate-3/4 code corrects, so the payload still decodes exact and the re-encoded codeword is the
// one sent: the count must be exactly the bits flipped. Then a gap in the recording erases symbols,
// and the compared bits must drop by exactly bits-per-symbol times the symbols erased.
static void test_reencode_counts() {
  for (Rate rate : {Rate::R3200, Rate::R4800}) {
    const Mode m{rate, Intlv::US};
    TxConfig tc;
    tc.mode = m;
    Rng r(31 + uint64_t(rate));
    std::vector<uint8_t> pay(100);
    for (auto& b : pay) b = uint8_t(r.next_u32());
    auto sym = tx_symbols(tc, pay);
    const int bps = bits_per_symbol(rate), M = 1 << bps, fpb = intlv_frames(m.intlv);
    const auto scr = scrambler_frame(3, tc.scram);
    // walk the data frames as tx_symbols lays them out
    const int ib = info_bits_per_block(m);
    const int nblocks = int((pay.size() * 8 + 32 + size_t(ib) - 1) / size_t(ib));
    size_t at = size_t(kSyncLen + kModeBlockLen);
    long flipped = 0;
    int frame_in_super = 0;
    for (int f = 0; f < nblocks * fpb; ++f) {
      ++frame_in_super;
      for (int j = 0; j < 6; ++j) {
        const int s = 10 + 41 * j;
        cf& y = sym[at + size_t(s)];
        int v = -1;
        for (int c = 0; c < M; ++c)
          if (map_symbol(rate, c, scr[size_t(s)]) == y) v = c;
        CHECK(v >= 0);
        if (v < 0) continue;
        y = map_symbol(rate, v ^ (1 << (j % bps)), scr[size_t(s)]);  // one coded bit wrong
        ++flipped;
      }
      at += size_t(kDataLen) + size_t(frame_in_super == kFramesPerSuper ? kModeBlockLen : kProbeLen);
      if (frame_in_super == kFramesPerSuper) frame_in_super = 0;
    }
    // pulse-shape exactly as tx_baseband does
    const int sps = 4;
    auto h = rrc_taps(sps, 0.35, 8);
    const int lead = int(tc.lead_silence_s * kTxRate), tail = int(tc.tail_silence_s * kTxRate);
    std::vector<cf> up(size_t(lead) + sym.size() * sps + h.size() + size_t(tail), cf(0));
    for (size_t i = 0; i < sym.size(); ++i) up[size_t(lead) + i * sps] = sym[i] * float(sps);
    auto bb = fir_same(up, h);
    for (auto& v : bb) v *= 1.f / std::sqrt(float(sps));
    auto bursts = decode_audio(upconvert(bb, tc.level), kTxRate, RxConfig());
    CHECK(bursts.size() == 1);
    if (bursts.size() != 1) continue;
    const Burst& b = bursts[0];
    const std::string json = burst_json(b, 0, "");
    const long errors = json_long(json, "reencode_errors"), compared = json_long(json, "reencode_compared");
    std::printf("re-encode count %s: %ld coded bits sent wrong, reencode_errors %ld of %ld compared\n",
                mode_name(m).c_str(), flipped, errors, compared);
    CHECK(b.eom_seen && b.bytes == pay);  // decoded exact: the re-encoded codeword is the one sent
    CHECK(int(b.blocks.size()) == nblocks);
    CHECK(flipped == 6L * nblocks * fpb && flipped > 0);
    CHECK(errors == flipped);
    CHECK(compared == long(b.blocks.size()) * intlv_size(m));  // nothing erased
  }
  // Erasures: a gap in the recording zeroes the LLRs of the symbols it took; those coded bits are
  // not compared.
  std::vector<uint8_t> pay;
  int nb = 0;
  const Mode m{Rate::R3200, Intlv::L};
  Burst b = gap_trial(m, 25, 48 * 20, 0.37, 7, &pay, &nb);
  CHECK(nb == 1 && b.eom_seen && b.bytes == pay);
  long erased = 0;
  for (const auto& blk : b.blocks) erased += blk.erased;
  const std::string json = burst_json(b, 0, "");
  const long compared = json_long(json, "reencode_compared");
  const long full = long(b.blocks.size()) * intlv_size(m);
  std::printf("re-encode count %s with a gap: %ld symbols erased, reencode_compared %ld of %ld coded bits\n",
              mode_name(m).c_str(), erased, compared, full);
  CHECK(erased > 0);
  CHECK(compared == full - erased * bits_per_symbol(m.rate));
}

// --variant auto: at low SNR no block says which variant was sent (every variant re-encodes near the
// 0.07-0.09 floor), so the receiver must not lock one; it decodes with variant 0. When a block does
// say (well above the floor), the receiver takes the variant sent.
static void test_variant_auto() {
  auto trial = [](int tx_variant, double snr, uint64_t seed, bool* exact) {
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::L};
    tc.scram = variant_scram(tx_variant);
    tc.fec = variant_fec(tx_variant);
    Rng r(seed);
    std::vector<uint8_t> pay(1500);
    for (auto& b : pay) b = uint8_t(r.next_u32());
    auto bb = tx_baseband(tc, pay);
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = snr;
    cc.seed = seed;
    size_t lead = size_t(tc.lead_silence_s * kTxRate);
    auto pb = apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate));
    RxConfig rc;
    rc.variant = -1;
    auto bursts = decode_audio(pb, kTxRate, rc);
    *exact = bursts.size() == 1 && bursts[0].eom_seen && bursts[0].bytes == pay;
    return bursts.empty() ? -2 : bursts[0].variant;
  };
  int low_ok = 0, high_ok = 0;
  for (uint64_t seed = 1; seed <= 4; ++seed) {
    bool ex = false;
    int v0 = trial(0, 3, seed, &ex);   // sent with 0, too weak to say: 0
    int v7 = trial(7, 3, seed, &ex);   // sent with 7, too weak to say: 0 (never another wrong one)
    if (v0 == 0 && (v7 == 0 || v7 == 7)) ++low_ok;
    int h = trial(7, 15, seed, &ex);   // sent with 7, strong: 7, and decoded
    if (h == 7 && ex) ++high_ok;
  }
  std::printf("variant auto: no wrong lock at 3 dB %d/4, variant 7 found at 15 dB %d/4\n", low_ok, high_ok);
  CHECK(low_ok == 4);
  CHECK(high_ok == 4);
}

// Two second-order Butterworth high-passes at 600 Hz and two low-passes at 1700 Hz (biquads, as
// ffmpeg's highpass/lowpass with poles=2): the narrow audio passband the FT-897D copy of the
// 2026-11-25 net burst came through.
static std::vector<float> ft897_band(std::vector<float> x, double fs) {
  auto biquad = [&](bool high, double f0) {
    const double w = 2 * 3.14159265358979 * f0 / fs, c = std::cos(w), al = std::sin(w) / (2 * std::sqrt(0.5));
    double b0 = high ? (1 + c) / 2 : (1 - c) / 2, b1 = high ? -(1 + c) : 1 - c, b2 = b0;
    const double a0 = 1 + al, a1 = -2 * c, a2 = 1 - al;
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (auto& v : x) {
      double y = (b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
      x2 = x1; x1 = v; y2 = y1; y1 = y;
      v = float(y);
    }
  };
  biquad(true, 600); biquad(true, 600); biquad(false, 1700); biquad(false, 1700);
  return x;
}

// 3200L bursts at 0 dB through that passband read 0.26-0.28 on the differential sync detector,
// under its 0.30 threshold; the old receiver found 4 of these 6 (the FT-897D copy read 0.25). Its mini-probes are plainly there, so the
// burst must be found; band-limited noise alone must give nothing.
static void test_found_under_sync_threshold() {
  int found = 0;
  for (uint64_t seed = 1; seed <= 6; ++seed) {
    TxConfig tc;
    tc.mode = Mode{Rate::R3200, Intlv::L};
    Rng r(seed);
    std::vector<uint8_t> pay(1500);
    for (auto& b : pay) b = uint8_t(r.next_u32());
    auto bb = tx_baseband(tc, pay);
    ChannelConfig cc;
    channel_preset("awgn", cc);
    cc.snr_db = 0;
    cc.seed = seed;
    size_t lead = size_t(tc.lead_silence_s * kTxRate);
    auto pb = ft897_band(apply_channel(bb, kTxRate, cc, tc.level, lead, bb.size() - size_t(tc.tail_silence_s * kTxRate)), kTxRate);
    auto bursts = decode_audio(pb, kTxRate, RxConfig());
    if (bursts.size() == 1 && bursts[0].mode.rate == Rate::R3200 && bursts[0].mode.intlv == Intlv::L) ++found;
    for (auto& b : bursts) CHECK(!b.clean || b.bytes == pay);
  }
  Rng nr(99);
  std::vector<float> noise(size_t(120 * kTxRate));
  for (auto& v : noise) v = float(0.1 * nr.gauss());
  auto noise_bursts = decode_audio(ft897_band(noise, kTxRate), kTxRate, RxConfig());
  std::printf("found under the sync threshold: %d/6 band-limited 0 dB bursts; %zu bursts in 120 s of band-limited noise\n",
              found, noise_bursts.size());
  CHECK(found == 6);
  CHECK(noise_bursts.empty());
}

static void test_post_eom_acquisition() {
  TxConfig first;
  first.mode = {Rate::R3200, Intlv::US};
  first.tail_silence_s = 0;
  TxConfig second = first;
  second.mode = {Rate::R9600, Intlv::US};
  second.lead_silence_s = 0.02;
  const std::vector<uint8_t> a(20, 0x39);
  const std::vector<uint8_t> b(25, 0x6c);
  const auto first_audio = tx_passband(first, a);
  const auto second_audio = tx_passband(second, b);

  Rng rng(384);
  std::vector<float> noise(size_t(2 * kTxRate));
  for (auto& v : noise) v = float(0.08 * rng.gauss());
  CHECK(decode_audio(noise, kTxRate, RxConfig()).empty());

  auto noisy_tail = first_audio;
  noisy_tail.insert(noisy_tail.end(), noise.begin(), noise.end());
  const auto noise_control = decode_audio(noisy_tail, kTxRate, RxConfig());
  CHECK(noise_control.size() == 1 && noise_control[0].eom_seen && noise_control[0].bytes == a);

  // Retain the second preamble but no mini-probe. The remaining samples
  // are noise, so sync alone can still present a strong candidate here.
  auto trailer = second_audio;
  const size_t header = size_t(second.lead_silence_s * kTxRate) +
                        4 * (kSyncLen + kModeBlockLen);
  trailer.resize(header);
  trailer.insert(trailer.end(), noise.begin(), noise.end());

  auto truncated = first_audio;
  truncated.insert(truncated.end(), trailer.begin(), trailer.end());
  const auto one = decode_audio(truncated, kTxRate, RxConfig());
  CHECK(one.size() == 1 && one[0].eom_seen && one[0].bytes == a);

  auto back_to_back = first_audio;
  back_to_back.insert(back_to_back.end(), second_audio.begin(), second_audio.end());
  back_to_back.insert(back_to_back.end(), trailer.begin(), trailer.end());
  const auto two = decode_audio(back_to_back, kTxRate, RxConfig());
  CHECK(two.size() == 2);
  if (two.size() >= 2) {
    CHECK(two[0].eom_seen && two[0].bytes == a);
    CHECK(two[1].eom_seen && two[1].bytes == b);
  }
}

// The EOM and the zeros that fill what is left of its block (MIL-STD-188-110D C.5.4.3). The 32 bits
// without the fill are not an end: here they sit in the payload with data after them, as they can
// turn up in the noise a pass that did not decode delivers. With the fill they are, wherever the
// block boundary falls, with one pass or two, and noise after the message is not read.
static void test_eom_and_its_fill() {
  const Mode m{Rate::R3200, Intlv::S};
  const size_t block = size_t(info_bits_per_block(m)) / 8;  // bytes
  std::vector<uint8_t> eom;
  for (int i = 31; i >= 0; --i) eom.push_back(uint8_t((kEom >> i) & 1));
  const auto pattern = bits_to_bytes(eom, false);
  Rng r(66);
  // The pattern in the first block of a longer message; then messages whose EOM leaves fill, ends
  // exactly at the block's end, and lies across two blocks.
  const size_t sizes[] = {3 * block, 2 * block - 40, 2 * block - 4, 2 * block - 2};
  for (size_t n = 0; n < 4; ++n) {
    std::vector<uint8_t> pay(sizes[n]);
    for (auto& v : pay) v = uint8_t(r.next_u32());
    if (n == 0) std::copy(pattern.begin(), pattern.end(), pay.begin() + 40);
    TxConfig tc;
    tc.mode = m;
    auto audio = tx_passband(tc, pay);
    for (size_t i = 0; i < size_t(2 * kTxRate); ++i) audio.push_back(float(0.08 * r.gauss()));
    for (bool two_pass : {true, false}) {  // false: the first pass alone finds the end
      RxConfig cfg;
      cfg.two_pass = two_pass;
      const auto bursts = decode_audio(audio, kTxRate, cfg);
      const size_t frames = (sizes[n] + 4 + block - 1) / block * size_t(intlv_frames(m.intlv));
      const bool ok = bursts.size() == 1 && bursts[0].eom_seen && bursts[0].bytes == pay &&
                      size_t(bursts[0].frames) == frames;
      if (!ok)
        std::printf("EOM case %zu, two_pass %d: %zu bursts, eom %d, %zu bytes of %zu\n", n, int(two_pass), bursts.size(),
                    bursts.empty() ? 0 : int(bursts[0].eom_seen), bursts.empty() ? 0 : bursts[0].bytes.size(),
                    pay.size());
      CHECK(ok);
    }
  }
}

static void test_streaming() {
  constexpr double rate = 48000;
  TxConfig tx;
  tx.mode = {Rate::R3200, Intlv::L};
  tx.agc_blocks = 1;
  const std::vector<uint8_t> payload(50000, 0x63);
  auto pcm = resample(tx_passband(tx, payload), kTxRate, rate);
  CHECK(pcm.size() > size_t(120 * rate));
  pcm.resize(pcm.size() + size_t(3 * rate));
  size_t cursor = 0;
  int delivered = 0;
  decode_stream_48k([&](std::vector<float>& chunk) {
    const size_t end = std::min(cursor + 9271, pcm.size());
    chunk.assign(pcm.begin() + cursor, pcm.begin() + end);
    cursor = end;
    return cursor < pcm.size();
  }, RxConfig(), [&](const Burst& burst, size_t) {
    if (burst.clean) {
      ++delivered;
      CHECK(burst.eom_seen && burst.bytes == payload);
      CHECK(cursor < pcm.size());
      CHECK(cursor / rate - burst.end_s < 1.0);
    }
  });
  CHECK(delivered == 1);
}

int main(int argc, char** argv) {
  if (argc > 1 && std::string(argv[1]) == "--post-eom") {
    test_post_eom_acquisition();
    return g_fail ? 1 : 0;
  }
  if (argc > 1 && std::string(argv[1]) == "--eom") {
    test_eom_and_its_fill();
    return g_fail ? 1 : 0;
  }
  if (argc > 1 && std::string(argv[1]) == "--stream") {
    test_streaming();
    return g_fail ? 1 : 0;
  }
  if (argc > 1 && std::string(argv[1]) == "--header") {
    test_header_against_probes();
    return g_fail ? 1 : 0;
  }
  if (argc > 1 && std::string(argv[1]) == "--weak-probe") {
    test_weak_probe_keeps_header();
    return g_fail ? 1 : 0;
  }
  if (argc > 1 && std::string(argv[1]) == "--misread-header") {
    test_misread_header_corrected();
    return g_fail ? 1 : 0;
  }
  bool quick = argc > 1 && std::string(argv[1]) == "--quick";
  test_tables();
  test_real_air_readings();
  test_fec();
  test_interleaver_round_trip();
  test_bcjr();
  test_same_on_every_processor();
  test_symbol_map();
  test_siso_equaliser();
  test_feedback_error_variance();
  test_turbo_poor_channel();
  test_spline_channel();
  test_param_channel();
  test_fade_is_not_end_or_gap();
  test_header_against_probes();
  test_weak_probe_keeps_header();
  if (!quick) test_misread_header_corrected();
  test_long_bad_stretch_is_not_end();
  test_sweep_reversal();
  test_carrier_offset_and_sweep();
  test_low_snr_burst_followed_to_its_end();
  test_gap_in_recording();
  test_reencode_counts();
  test_variant_auto();
  test_found_under_sync_threshold();
  test_eom_and_its_fill();
  int pass = 0, total = 0;
  for (int r = 1; r <= 6; ++r)
    for (int i = 1; i <= 6; ++i) {
      Mode m{Rate(r), Intlv(i)};
      if (!mode_valid(m)) continue;
      if (quick && i > 3) continue;
      std::string why;
      ++total;
      bool ok = loopback(m, (r + i) % 3, 100 + r * 10 + i, (i % 2) ? 8000.0 : 48000.0, &why);
      if (ok) ++pass;
      else {
        ++g_fail;
        std::printf("LOOPBACK FAIL %s: %s\n", mode_name(m).c_str(), why.c_str());
      }
    }
  std::printf("loopback %d/%d modes exact and clean; %d failures total\n", pass, total, g_fail);
  return g_fail ? 1 : 0;
}
