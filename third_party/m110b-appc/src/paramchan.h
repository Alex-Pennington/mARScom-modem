// Parametric two-path channel for round 0 of the turbo equaliser (docs/TURBO.md, "Round 5").
//
// The T/2 impulse response of a two-path HF channel is two pulse-shaped copies of the transmit
// pulse: g[i] = sum_p a_p(t) P(i - kG + base - D_p), with P the raised cosine of the root-raised-
// cosine transmit and receive filters (rolloff 0.35), a_p(t) the complex gain of path p and D_p its
// delay in T/2 samples. That is 2 complex gains and 2 real delays in place of 29 taps. The fit:
//  1. the delays by variable projection over windows of mini-probes (the 31 known symbols after each
//     256-symbol frame, MIL-STD-188-110B Appendix C section C.5; a window is 24 probes, about 3 s):
//     for a pair of delays the gains of every probe are two complex linear unknowns, the residual of
//     the pair is searched on a coarse grid (first window) and refined by a pattern search;
//  2. the gains at every probe, from the same equations, with their error covariance;
//  3. the gains between the probes as a Gaussian process with the Watterson Doppler model (Gaussian
//     power spectrum of standard deviation sigma_f about a mean shift f0; MIL-STD-188-110B Appendix C
//     section C.6, ITU-R F.520), which is what a Kalman smoother with that process model computes;
//     sigma_f, f0 and a noise scale are estimated from the probes' own gains, nothing is taken from
//     the simulator.
// A symbol-resolved channel then comes from the posterior mean of the gains at that symbol.
#pragma once
#include <cstdint>
#include <vector>

#include "dsp.h"
#include "turbo.h"

namespace appc {

constexpr int kParamPaths = 2;

// Raised cosine (rolloff 0.35) at x T/2 samples from the pulse centre; P(0) = 1.
double rc_pulse(double x);

struct KnownRun {
  long k = 0;           // symbol index of s[0]
  std::vector<cd> s;    // known symbols
};

struct ParamFitOpt {
  double dlo = -12, dhi = 12;  // delay search range, T/2 samples as n - 2k
  int win_probes = 24;         // probes sharing one pair of delays
  int pulse_half = 4;          // pulse half-width used in the equations, symbols
  double sym_rate = 2400.0;
  double doppler_hz = -1;      // > 0 fixes sigma_f (otherwise estimated)
};

struct ParamChannel {
  bool ok = false;
  struct Win {
    double kc = 0;       // symbol index of the window's centre
    double D[kParamPaths] = {0, 0};
    double nvar = 0;     // residual variance per T/2 sample
    int neq = 0;
    double res_per_eq = 0;
  };
  std::vector<Win> win;
  double sigma_hz = 0, f0_hz = 0, kappa = 1;  // the Doppler model that was estimated
  double power[kParamPaths] = {0, 0};          // mean path power
  double nvar = 0;                             // mean residual variance per T/2 sample
  double sym_rate = 2400.0;
  // Gaussian-process state, one per path
  std::vector<double> tk;                      // symbol index of each probe's gain estimate
  std::vector<cd> w[kParamPaths];              // M^-1 y
  std::vector<cd> L[kParamPaths];              // Cholesky factor of M (m x m, row-major)
  std::vector<cd> ymeas[kParamPaths];          // the per-probe gain estimates
  // Taps on the receiver's window at symbol position k and timing reference `base`:
  // g[i] = sum_p a_p(k) P(i - kG + base - D_p(k)), i = 0..kTurboNg-1. extra_var: variance of the
  // channel error, summed over the paths (add it, times the symbol power, to the noise variance).
  void eval(double k, int base, cd* g, double* extra_var, double* nvar_here = nullptr) const;
  void gains(double k, cd* a, double* pv) const;  // a[p], posterior variance pv[p]
  void delays(double k, double* d) const;
};

// Fit over the known runs (sorted by k). False when there are fewer than 3 runs.
bool fit_param_channel(const std::vector<cf>& r, const std::vector<KnownRun>& runs, const ParamFitOpt& opt,
                       ParamChannel& out);

}  // namespace appc
