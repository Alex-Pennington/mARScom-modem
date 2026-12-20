#include "turbo.h"

#include <algorithm>
#include <cmath>

#include "appc_tx.h"

namespace appc {

namespace {

// Normalised autocorrelation of the matched-filter output noise at T/2 lags (as appc_rx.cpp).
const std::vector<double>& noise_acf() {
  static std::vector<double> acf = [] {
    auto h = rrc_taps(4, 0.35, 8);
    std::vector<double> a(kTurboNf + 1, 0.0);
    double e0 = 0;
    for (float v : h) e0 += double(v) * v;
    for (int l = 0; l <= kTurboNf; ++l) {
      double acc = 0;
      for (size_t i = 0; i + size_t(2 * l) < h.size(); ++i) acc += double(h[i]) * h[i + size_t(2 * l)];
      a[size_t(l)] = acc / e0;
    }
    return a;
  }();
  return acf;
}

// Cholesky solve of A x = b (A Hermitian positive definite, n x n row-major), in place.
bool solve_hpd(std::vector<cd>& A, std::vector<cd>& b, int n) {
  for (int j = 0; j < n; ++j) {
    double d = A[size_t(j) * n + j].real();
    for (int k = 0; k < j; ++k) d -= std::norm(A[size_t(j) * n + k]);
    if (!(d > 1e-12)) return false;
    d = std::sqrt(d);
    A[size_t(j) * n + j] = cd(d);
    for (int i = j + 1; i < n; ++i) {
      cd v = A[size_t(i) * n + j];
      for (int k = 0; k < j; ++k) v -= A[size_t(i) * n + k] * std::conj(A[size_t(j) * n + k]);
      A[size_t(i) * n + j] = v / d;
    }
  }
  for (int i = 0; i < n; ++i) {
    cd v = b[size_t(i)];
    for (int k = 0; k < i; ++k) v -= A[size_t(i) * n + k] * b[size_t(k)];
    b[size_t(i)] = v / A[size_t(i) * n + i].real();
  }
  for (int i = n - 1; i >= 0; --i) {
    cd v = b[size_t(i)];
    for (int k = i + 1; k < n; ++k) v -= std::conj(A[size_t(k) * n + i]) * b[size_t(k)];
    b[size_t(i)] = v / A[size_t(i) * n + i].real();
  }
  return true;
}

}  // namespace

// Columns of the channel matrix for one segment: cols[(m + H) * Nf + i] = g[(i - D) + 2m + G].
static void seg_columns(const TurboSeg& sg, std::vector<cd>& cols) {
  const int G = kTurboG, D = kTurboD, Nf = kTurboNf, Nc = kTurboCols, H = kTurboGuard;
  cols.assign(size_t(Nc) * size_t(Nf), cd(0));
  for (int mi = 0; mi < Nc; ++mi) {
    const int m = mi - H;
    for (int i = 0; i < Nf; ++i) {
      int o = (i - D) + 2 * m;
      if (o >= -G && o <= G) cols[size_t(mi) * size_t(Nf) + size_t(i)] = sg.g[size_t(o + G)];
    }
  }
}

// f = (noise + sum_m vbar_m c_m c_m^H with the own symbol at unit variance)^-1 c_0 and mu = f^H c_0.
static bool seg_filter(const TurboSeg& sg, const std::vector<cd>& cols, const double* vbar, std::vector<cd>& f,
                       double& mu) {
  const int Nf = kTurboNf, Nc = kTurboCols, H = kTurboGuard;
  const auto& acf = noise_acf();
  std::vector<cd> A(size_t(Nf) * size_t(Nf));
  for (int i = 0; i < Nf; ++i)
    for (int j = 0; j < Nf; ++j) {
      int l = std::abs(i - j);
      A[size_t(i) * size_t(Nf) + size_t(j)] = cd(sg.nvar * (l < int(acf.size()) ? acf[size_t(l)] : 0.0));
    }
  for (int i = 0; i < Nf; ++i) A[size_t(i) * size_t(Nf) + size_t(i)] += cd(0.1 * sg.nvar + 1e-4);
  for (int mi = 0; mi < Nc; ++mi) {
    const double w = (mi == H) ? 1.0 : vbar[mi];
    if (w <= 0) continue;
    const cd* c = &cols[size_t(mi) * size_t(Nf)];
    for (int i = 0; i < Nf; ++i) {
      if (c[i] == cd(0)) continue;
      const cd wc = w * c[i];
      for (int j = 0; j < Nf; ++j) A[size_t(i) * size_t(Nf) + size_t(j)] += wc * std::conj(c[j]);
    }
  }
  const cd* c0 = &cols[size_t(H) * size_t(Nf)];
  f.assign(c0, c0 + Nf);
  if (!solve_hpd(A, f, Nf)) return false;
  cd m(0);
  for (int i = 0; i < Nf; ++i) m += std::conj(f[size_t(i)]) * c0[i];
  mu = std::min(std::max(m.real(), 1e-6), 0.999999);
  return true;
}

void siso_mmse(const SisoEqIn& in, SisoEqOut& out) {
  const int n = in.nsym;
  const int G = kTurboG, D = kTurboD, Nf = kTurboNf, Nc = kTurboCols, H = kTurboGuard;
  out.shat.assign(size_t(n), cd(0));
  out.mu.assign(size_t(n), 0.f);
  out.sig2.assign(size_t(n), 1.f);
  const std::vector<cf>& r = *in.r;
  std::vector<cd> cols, f, rho;
  std::vector<double> vbar(static_cast<size_t>(Nc));
  for (int s0 = 0; s0 < n; s0 += kTurboSeg) {
    const int s1 = std::min(n, s0 + kTurboSeg);
    const size_t sg = size_t(s0 / kTurboSeg);
    if (sg >= in.seg.size() || in.seg[sg].g.size() != size_t(kTurboNg)) continue;
    const auto& g = in.seg[sg].g;
    seg_columns(in.seg[sg], cols);
    for (int mi = 0; mi < Nc; ++mi) {
      const int m = mi - H;
      double acc = 0;
      for (int s = s0; s < s1; ++s) acc += in.var[size_t(s - m + H)];
      vbar[size_t(mi)] = acc / double(s1 - s0);
    }
    double mu;
    if (!seg_filter(in.seg[sg], cols, vbar.data(), f, mu)) continue;
    const double sig2 = std::max(mu * (1.0 - mu), 1e-7);
    // residual after cancelling every symbol's mean, on the samples this segment's windows read
    const long nlo = 2 * (in.k0 + s0) + in.base - D, nhi = 2 * (in.k0 + s1 - 1) + in.base + D;
    rho.assign(size_t(nhi - nlo + 1), cd(0));
    for (long nn = nlo; nn <= nhi; ++nn) {
      cd v = (nn >= 0 && nn < long(r.size())) ? cd(r[size_t(nn)]) : cd(0);
      long jl = (nn - in.base - G + 1) / 2 - 1, jh = (nn - in.base + G) / 2 + 1;
      for (long j = jl; j <= jh; ++j) {
        long o = nn - 2 * j - in.base;
        if (o < -G || o > G) continue;
        long si = j - in.k0;
        if (si < -H || si >= n + H) continue;
        v -= g[size_t(o + G)] * in.mean[size_t(si + H)];
      }
      rho[size_t(nn - nlo)] = v;
    }
    for (int s = s0; s < s1; ++s) {
      const long c = 2 * (in.k0 + s) + in.base;
      cd z(0);
      for (int i = 0; i < Nf; ++i) z += std::conj(f[size_t(i)]) * rho[size_t(c + i - D - nlo)];
      out.shat[size_t(s)] = z + mu * in.mean[size_t(s + H)];
      out.mu[size_t(s)] = float(mu);
      out.sig2[size_t(s)] = float(sig2);
    }
  }
}

// Sequential soft-feedback DFE: the first round, which has no priors. The symbols already passed
// (m > 0) are fed back as posterior means computed from this pass's own outputs, and the filter is
// designed for the variance that remains in them, so a doubtful decision is cancelled partly and
// the next symbols are not driven off by a full-size wrong feedback.
void siso_dfe_soft(const SisoEqIn& in, const SymbolMap& sm, const uint8_t* scr, const float* la, SisoEqOut& out) {
  const int n = in.nsym;
  const int D = kTurboD, Nf = kTurboNf, Nc = kTurboCols, H = kTurboGuard;
  out.shat.assign(size_t(n), cd(0));
  out.mu.assign(size_t(n), 0.f);
  out.sig2.assign(size_t(n), 1.f);
  const std::vector<cf>& r = *in.r;
  std::vector<cd> cols, f, mean(in.mean);
  std::vector<double> vbar(static_cast<size_t>(Nc));
  const int bps = sm.bps();
  // `mean` holds, for the symbols still ahead, their prior (zero without priors); each symbol passed
  // is replaced by its posterior (this pass's observation together with the prior).
  if (!la)
    for (int s = 0; s < n; ++s) mean[size_t(H + s)] = cd(0);
  for (int s0 = 0; s0 < n; s0 += kTurboSeg) {
    const int s1 = std::min(n, s0 + kTurboSeg);
    const size_t sg = size_t(s0 / kTurboSeg);
    if (sg >= in.seg.size() || in.seg[sg].g.size() != size_t(kTurboNg)) continue;
    seg_columns(in.seg[sg], cols);
    double vfb = 0.0, mu = 0.5;
    for (int pass = 0; pass < 4; ++pass) {
      for (int mi = 0; mi < Nc; ++mi) {
        const int m = mi - H;
        double acc = 0;
        for (int s = s0; s < s1; ++s) {
          const int q = s - m;  // data index of the symbol k - m
          double v;
          if (q < 0 || q >= n) v = in.var[size_t(q + H)];  // guard (known or not)
          else if (m > 0) v = std::min<double>(vfb, in.var[size_t(q + H)]);  // passed: posterior
          else v = in.var[size_t(q + H)];                                       // ahead: prior
          acc += v;
        }
        vbar[size_t(mi)] = acc / double(s1 - s0);
      }
      if (!seg_filter(in.seg[sg], cols, vbar.data(), f, mu)) break;
      vfb = sm.posterior_var((1.0 - mu) / mu);
    }
    if (f.empty()) continue;
    const double sig2 = std::max(mu * (1.0 - mu), 1e-7);
    // cancellation taps b_m = f^H c_m for every symbol but the own one: the passed ones (m > 0) by
    // their posterior means, the ones ahead (m < 0) by their prior means
    std::vector<cd> b(size_t(Nc), cd(0));
    for (int mi = 0; mi < Nc; ++mi) {
      if (mi == H) continue;
      const cd* c = &cols[size_t(mi) * size_t(Nf)];
      cd v(0);
      for (int i = 0; i < Nf; ++i) v += std::conj(f[size_t(i)]) * c[i];
      b[size_t(mi)] = v;
    }
    for (int s = s0; s < s1; ++s) {
      const long c = 2 * (in.k0 + s) + in.base;
      cd z(0);
      for (int i = 0; i < Nf; ++i) {
        long idx = c + i - D;
        if (idx >= 0 && idx < long(r.size())) z += std::conj(f[size_t(i)]) * cd(r[size_t(idx)]);
      }
      for (int mi = 0; mi < Nc; ++mi)
        if (mi != H) z -= b[size_t(mi)] * mean[size_t(H + s - (mi - H))];
      out.shat[size_t(s)] = z;
      out.mu[size_t(s)] = float(mu);
      out.sig2[size_t(s)] = float(sig2);
      cd pm;
      float pv;
      sm.posterior(z / mu, sig2 / (mu * mu), scr[s], la ? la + size_t(s) * size_t(bps) : nullptr, pm, pv);
      mean[size_t(H + s)] = pm;
    }
  }
}

SymbolMap::SymbolMap(Rate r) {
  bps_ = bits_per_symbol(r);
  M_ = 1 << bps_;
  nscr_ = (r == Rate::R3200 || r == Rate::R4800) ? 8 : M_;
  pts_.resize(size_t(nscr_) * size_t(M_));
  for (int s = 0; s < nscr_; ++s)
    for (int v = 0; v < M_; ++v) pts_[size_t(s) * size_t(M_) + size_t(v)] = cd(map_symbol(r, v, s));
}

void SymbolMap::prior(const float* la, int scr, cd& mean, float& var) const {
  double p[64];
  p[0] = 1.0;
  int cnt = 1;
  // build P(v) bit by bit, MSB first: v = (v << 1) | bit
  for (int b = 0; b < bps_; ++b) {
    double l = std::min(30.0, std::max(-30.0, double(la[b])));
    double p0 = 1.0 / (1.0 + std::exp(-l)), p1 = 1.0 - p0;
    for (int v = cnt - 1; v >= 0; --v) {
      double q = p[v];
      p[2 * v] = q * p0;
      p[2 * v + 1] = q * p1;
    }
    cnt *= 2;
  }
  cd mu(0);
  double e2 = 0;
  const cd* pt = &pts_[size_t(scr % nscr_) * size_t(M_)];
  for (int v = 0; v < M_; ++v) {
    mu += p[v] * pt[v];
    e2 += p[v] * std::norm(pt[v]);
  }
  mean = mu;
  var = float(std::max(0.0, e2 - std::norm(mu)));
}

// Posterior mean and variance of a symbol observed as y = x + noise (noise variance su2), no prior.
void SymbolMap::posterior(cd y, double su2, int scr, const float* la, cd& mean, float& var) const {
  double p[64], d[64], dm = 1e30;
  const cd* pt = &pts_[size_t(scr % nscr_) * size_t(M_)];
  const double inv = 1.0 / std::max(su2, 1e-7);
  for (int v = 0; v < M_; ++v) {
    d[v] = std::norm(y - pt[v]) * inv;
    if (la)  // minus the log prior of the bits of v
      for (int b = 0; b < bps_; ++b) {
        const double l = std::min(30.0, std::max(-30.0, double(la[b])));
        const double sgn = ((v >> (bps_ - 1 - b)) & 1) ? -1.0 : 1.0;
        d[v] += std::log1p(std::exp(-sgn * l));
      }
    dm = std::min(dm, d[v]);
  }
  double sum = 0;
  for (int v = 0; v < M_; ++v) {
    p[v] = std::exp(-(d[v] - dm));
    sum += p[v];
  }
  cd mu(0);
  double e2 = 0;
  for (int v = 0; v < M_; ++v) {
    mu += (p[v] / sum) * pt[v];
    e2 += (p[v] / sum) * std::norm(pt[v]);
  }
  mean = mu;
  var = float(std::max(0.0, e2 - std::norm(mu)));
}

// Mean posterior variance over the constellation at noise variance su2 (a small table, built once).
double SymbolMap::posterior_var(double su2) const {
  if (post_tab_.empty()) {
    const int NG = 33;
    post_tab_.resize(NG);
    Rng rg(7);
    for (int gi = 0; gi < NG; ++gi) {
      const double s2 = std::pow(10.0, -4.0 + 4.0 * gi / (NG - 1));  // 1e-4 .. 1
      double acc = 0;
      const int T = 200;
      for (int t = 0; t < T; ++t) {
        int v = int(rg.next_u32() % unsigned(M_));
        cd y = pts_[size_t(v)] + std::sqrt(s2 / 2) * cd(rg.gauss(), rg.gauss());
        cd pm;
        float pv;
        posterior(y, s2, 0, nullptr, pm, pv);
        acc += pv;
      }
      post_tab_[size_t(gi)] = acc / T;
    }
  }
  const int NG = int(post_tab_.size());
  double x = (std::log10(std::max(su2, 1e-4)) + 4.0) / 4.0 * (NG - 1);
  if (x >= NG - 1) return post_tab_[size_t(NG - 1)];
  int i0 = int(x);
  double fr = x - i0;
  return post_tab_[size_t(i0)] * (1 - fr) + post_tab_[size_t(i0 + 1)] * fr;
}

void SymbolMap::llrs(cd shat, double mu, double sig2, int scr, float* out, float clip) const {
  double d[64];
  const cd* pt = &pts_[size_t(scr % nscr_) * size_t(M_)];
  for (int v = 0; v < M_; ++v) d[v] = std::norm(shat - mu * pt[v]);
  const double inv = 1.0 / std::max(sig2, 1e-7);
  for (int b = 0; b < bps_; ++b) {
    const int mask = 1 << (bps_ - 1 - b);
    double m0 = 1e30, m1 = 1e30;
    for (int v = 0; v < M_; ++v) {
      if (v & mask) m1 = std::min(m1, d[v]);
      else m0 = std::min(m0, d[v]);
    }
    double l = (m1 - m0) * inv;
    out[b] = float(std::min<double>(clip, std::max<double>(-clip, l)));
  }
}

}  // namespace appc
