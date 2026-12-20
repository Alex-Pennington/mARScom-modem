// Block-wide time-varying channel estimate for the Appendix C receiver.
//
// The channel of one burst changes slowly: the standard's fading channels (MIL-STD-188-110B
// Appendix C, Tables C-XVI/C-XVII, 1 Hz two-sided fading bandwidth) keep the Doppler spectrum inside
// about +-2 Hz, so each tap of the T/2 impulse response is a band-limited function of time. The
// estimator fits all taps over a span of frames at once as a uniform cubic B-spline in time (a basis
// expansion with a knot every `knot` symbols), by regularised least squares against every symbol of
// the span: the known symbols (the 31-symbol mini-probes after each 256-symbol data frame and the
// preamble, Appendix C section C.5, see docs/SPEC-NOTES.md) exactly, the data symbols by their
// decisions or soft decisions. One banded Cholesky solve gives the channel at every symbol, instead
// of one static estimate at each probe from +-32 neighbours.
#pragma once
#include <cstdint>
#include <vector>

#include "dsp.h"
#include "turbo.h"

namespace appc {

struct SplineChannel {
  bool ok = false;
  int base = 0;          // r[n] ~ sum_k s_k g_k[n - 2k - base + kTurboG]
  long ka = 0, kb = 0;   // symbol span the fit covers
  int knot = 144;        // symbols between knots
  int nk = 0;            // knots (control points) per tap
  double nvar = 1e-2;    // residual variance per T/2 sample
  std::vector<cd> c;     // nk * kTurboNg control points, knot-major
  // channel taps at symbol position k (k outside [ka, kb) is clamped); g has kTurboNg entries
  // shift: taps on a timing reference `shift` T/2 samples later, g[i] = g_model[i + shift]
  void eval(double k, cd* g, int shift = 0) const;
};

struct SplineFit {
  int knot = 144;
  double ridge = 1e-3;    // relative to the mean diagonal of the normal equations
  double smooth = 0.0;    // second-difference penalty on the control points, relative as above
};

// Fit over symbols [ka, ka + mean.size()). use[i] = 0 leaves symbol i out of the model (its
// contribution is not modelled; equations touching it are skipped); var[i] is the variance of
// symbol i about mean[i] (0 for a known symbol or a hard decision believed exact).
SplineChannel fit_spline_channel(const std::vector<cf>& r, int base, long ka, const std::vector<cd>& mean,
                                 const std::vector<float>& var, const std::vector<uint8_t>& use,
                                 const SplineFit& opt);

}  // namespace appc
