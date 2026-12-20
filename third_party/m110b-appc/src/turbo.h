// Turbo equalisation building blocks for the Appendix C receiver: a soft-in soft-out MMSE equaliser
// with soft interference cancellation (Tuchler, Koetter, Singer, "Turbo equalization: principles and
// new results", IEEE Trans. Commun. 50(5), 2002) and the bit/symbol mapping around it.
// Waveform facts follow MIL-STD-188-110B Appendix C (see docs/SPEC-NOTES.md for the sections read).
#pragma once
#include <cstdint>
#include <vector>

#include "dsp.h"
#include "tables.h"

namespace appc {

// Channel model of one 32-symbol segment, on the receiver's T/2 grid: sample n holds
// sum_j s_j g[n - 2j - base + kTurboG] plus noise of variance nvar (matched-filter output).
constexpr int kTurboG = 14;                    // CIR half-span in T/2 samples
constexpr int kTurboNg = 2 * kTurboG + 1;
constexpr int kTurboD = kTurboG + 2;           // equaliser half-span in T/2 samples
constexpr int kTurboNf = 2 * kTurboD + 1;
constexpr int kTurboCols = kTurboNf;           // symbols k-16 .. k+16 reach the window
constexpr int kTurboGuard = 16;                // symbols either side of the data the equaliser sees
#ifndef APPC_TURBO_SEG
#define APPC_TURBO_SEG 32
#endif
constexpr int kTurboSeg = APPC_TURBO_SEG;

struct TurboSeg {
  std::vector<cd> g;   // kTurboNg taps
  double nvar = 1e-2;
};

struct SisoEqIn {
  const std::vector<cf>* r = nullptr;  // received samples at T/2
  long k0 = 0;                         // symbol index of the first data symbol
  int base = 0;                        // sample of symbol k is 2k + base
  int nsym = 0;                        // data symbols in the frame
  // prior statistics for symbols -kTurboGuard .. nsym+kTurboGuard-1 (index + kTurboGuard);
  // known symbols carry var 0
  std::vector<cd> mean;
  std::vector<float> var;
  int seglen = kTurboSeg;              // symbols per segment (one channel and filter each)
  std::vector<TurboSeg> seg;           // one per seglen symbols
};

struct SisoEqOut {
  std::vector<cd> shat;    // equaliser output per data symbol (biased: shat ~ mu s + noise)
  std::vector<float> mu;   // bias per symbol
  std::vector<float> sig2; // variance of the noise plus interference in shat
};

class SymbolMap;
// SISO MMSE equaliser with soft interference cancellation, sequential in the symbols. For every
// segment one filter f = (noise + sum_m v_m c_m c_m^H)^-1 c_0 is designed, with v_m the a priori
// variance of the symbol m steps back (m > 0: the posterior variance left after this pass, found by
// fixed-point iteration; m < 0: the decoder's prior variance; the symbol's own prior is left out, so
// the output is extrinsic). Symbols ahead are cancelled by their prior means, symbols passed by
// their posterior means (this pass's observation with the prior), known symbols exactly. Without
// priors (la null, all var 1, mean 0) it is the soft-feedback MMSE-DFE that starts the iteration:
// hard decisions fed back through taps of 0.5 to 1 spread one error over a frame, posterior means
// do not (docs/TURBO.md). la: a priori bit LLRs of the frame's data symbols (llr > 0: bit 0), or null.
void siso_dfe_soft(const SisoEqIn& in, const SymbolMap& sm, const uint8_t* scr, const float* la, SisoEqOut& out);

// Bit <-> symbol mapping for one rate: bits of a symbol number MSB first, point from map_symbol with
// the frame's scrambler value.
class SymbolMap {
 public:
  explicit SymbolMap(Rate r);
  int bps() const { return bps_; }
  int size() const { return M_; }
  double power() const { return power_; }  // mean |x|^2 (the 16/32/64-QAM tables are not unit power)
  cd point(int v, int scr) const { return pts_[size_t(scr % nscr_) * size_t(M_) + size_t(v)]; }
  // Mean and variance of a symbol whose bits have a priori LLRs `la` (llr > 0: bit 0 more likely).
  void prior(const float* la, int scr, cd& mean, float& var) const;
  // Max-log extrinsic LLRs of the bits from an equaliser output (shat ~ mu s, variance sig2).
  void posterior(cd y, double su2, int scr, const float* la, cd& mean, float& var) const;
  double posterior_var(double su2) const;
  void llrs(cd shat, double mu, double sig2, int scr, float* out, float clip = 30.f) const;

 private:
  int bps_ = 2, M_ = 4, nscr_ = 8;
  double power_ = 1.0;
  std::vector<cd> pts_;
  mutable std::vector<double> post_tab_;
};

}  // namespace appc
