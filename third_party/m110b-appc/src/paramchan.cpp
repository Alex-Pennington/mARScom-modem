#include "paramchan.h"

#include <algorithm>
#include <cmath>

namespace appc {
namespace {

constexpr double kRolloff = 0.35;
constexpr int kTabRes = 64;     // table entries per T/2 sample
constexpr double kTabMax = 24;  // table covers |x| <= kTabMax T/2 samples

double rc_exact(double x) {
  const double t = x / 2.0;  // symbols
  const double a = kRolloff;
  const double den = 1.0 - (2 * a * t) * (2 * a * t);
  const double sinc = std::fabs(t) < 1e-12 ? 1.0 : std::sin(kPi * t) / (kPi * t);
  if (std::fabs(den) < 1e-9) return (kPi / 4.0) * sinc;  // limit at 2 a t = +-1
  return sinc * std::cos(kPi * a * t) / den;
}

const std::vector<double>& pulse_table() {
  static const std::vector<double> tab = [] {
    std::vector<double> t(size_t(2 * kTabMax * kTabRes) + 3);
    for (size_t i = 0; i < t.size(); ++i) t[i] = rc_exact(double(i) / kTabRes - kTabMax);
    return t;
  }();
  return tab;
}

inline double pulse(double x) {
  const auto& tab = pulse_table();
  const double u = (x + kTabMax) * kTabRes;
  if (u < 0 || u >= double(tab.size() - 2)) return 0.0;
  const size_t i = size_t(u);
  const double f = u - double(i);
  return tab[i] * (1 - f) + tab[i + 1] * f;
}

struct Acc {
  cd A00{}, A01{}, A11{}, b0{}, b1{};
  double rr = 0;
  int neq = 0;
};

// Normal-equation sums of the two-path model over the equations a known run supports: the samples
// whose pulse support (+-W2 T/2 samples around each path's arrival) lies inside the run.
void accum(const std::vector<cf>& r, const KnownRun& run, double D0, double D1, int W2, Acc& a) {
  const long len = long(run.s.size());
  const double Dmax = std::max(D0, D1), Dmin = std::min(D0, D1);
  const long nlo = long(std::ceil(2.0 * double(run.k) + Dmax + W2));
  const long nhi = long(std::floor(2.0 * double(run.k + len - 1) + Dmin - W2));
  const double Dp[2] = {D0, D1};
  for (long n = std::max(0L, nlo); n <= nhi && n < long(r.size()); ++n) {
    cd u[2] = {cd(0), cd(0)};
    for (int p = 0; p < 2; ++p) {
      const long kmin = long(std::ceil((double(n) - Dp[p] - W2) / 2.0));
      const long kmax = long(std::floor((double(n) - Dp[p] + W2) / 2.0));
      for (long k = kmin; k <= kmax; ++k) {
        const long i = k - run.k;
        if (i < 0 || i >= len) continue;
        u[p] += run.s[size_t(i)] * pulse(double(n - 2 * k) - Dp[p]);
      }
    }
    const cd rv(r[size_t(n)]);
    a.A00 += std::norm(u[0]);
    a.A11 += std::norm(u[1]);
    a.A01 += std::conj(u[0]) * u[1];
    a.b0 += std::conj(u[0]) * rv;
    a.b1 += std::conj(u[1]) * rv;
    a.rr += std::norm(rv);
    ++a.neq;
  }
}

// Gains of one run from its sums; ridge relative to the mean diagonal.
struct Sol {
  cd x0, x1;
  double res = 0;
  double inv00 = 0, inv11 = 0;  // diagonal of (A + ridge)^-1
};

Sol solve2(const Acc& a) {
  Sol s;
  const double lam = 1e-3 * 0.5 * (a.A00.real() + a.A11.real()) + 1e-12;
  const cd a00 = a.A00 + lam, a11 = a.A11 + lam;
  const double det = (a00 * a11).real() - std::norm(a.A01);
  if (!(det > 1e-18)) {
    s.res = a.rr;
    s.inv00 = s.inv11 = 1e9;
    return s;
  }
  s.x0 = (a11 * a.b0 - a.A01 * a.b1) / det;
  s.x1 = (a00 * a.b1 - std::conj(a.A01) * a.b0) / det;
  // |r - A x|^2 = rr - 2 Re(x^H b) + x^H A x
  const cd xAx = std::conj(s.x0) * (a.A00 * s.x0 + a.A01 * s.x1) + std::conj(s.x1) * (std::conj(a.A01) * s.x0 + a.A11 * s.x1);
  s.res = std::max(0.0, a.rr - 2.0 * (std::conj(s.x0) * a.b0 + std::conj(s.x1) * a.b1).real() + xAx.real());
  s.inv00 = a11.real() / det;
  s.inv11 = a00.real() / det;
  return s;
}

struct DelaySearch {
  const std::vector<cf>& r;
  const std::vector<KnownRun>& runs;
  size_t i0, i1;
  int W2;
  double dlo, dhi;
  int neq_min = 12;

  double objective(double D0, double D1, int* neq_out = nullptr) const {
    double res = 0;
    int neq = 0;
    for (size_t i = i0; i < i1; ++i) {
      Acc a;
      accum(r, runs[i], D0, D1, W2, a);
      if (a.neq < 4) continue;
      res += solve2(a).res;
      neq += a.neq;
    }
    if (neq_out) *neq_out = neq;
    if (neq < neq_min) return 1e30;
    return res / double(neq);
  }

  void refine(double& D0, double& D1, double& best, double step0) const {
    best = objective(D0, D1);
    static const double dirs[8][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {-1, -1}, {1, -1}, {-1, 1}};
    for (double st = step0; st >= 0.03; st *= 0.5) {
      for (int iter = 0; iter < 40; ++iter) {
        bool moved = false;
        for (auto& d : dirs) {
          const double e0 = std::min(dhi, std::max(dlo, D0 + st * d[0])), e1 = std::min(dhi, std::max(dlo, D1 + st * d[1]));
          if (e0 == D0 && e1 == D1) continue;
          const double v = objective(e0, e1);
          if (v < best * (1 - 1e-9)) {
            best = v;
            D0 = e0;
            D1 = e1;
            moved = true;
            break;
          }
        }
        if (!moved) break;
      }
    }
  }

  void coarse(double& D0, double& D1, double& best) const {
    best = 1e300;
    D0 = dlo;
    D1 = dhi;
    for (double a = dlo; a <= dhi + 1e-9; a += 1.0)
      for (double b = a; b <= dhi + 1e-9; b += 1.0) {
        const double v = objective(a, b);
        if (v < best) {
          best = v;
          D0 = a;
          D1 = b;
        }
      }
  }
};

// Hermitian Cholesky M = L L^H (row-major, lower). False when not positive definite.
bool chol(std::vector<cd>& M, int n) {
  for (int j = 0; j < n; ++j) {
    double d = M[size_t(j) * n + j].real();
    for (int k = 0; k < j; ++k) d -= std::norm(M[size_t(j) * n + k]);
    if (!(d > 1e-14)) return false;
    d = std::sqrt(d);
    M[size_t(j) * n + j] = cd(d);
    for (int i = j + 1; i < n; ++i) {
      cd v = M[size_t(i) * n + j];
      for (int k = 0; k < j; ++k) v -= M[size_t(i) * n + k] * std::conj(M[size_t(j) * n + k]);
      M[size_t(i) * n + j] = v / d;
    }
  }
  return true;
}

void fwd(const std::vector<cd>& L, int n, std::vector<cd>& b) {  // L z = b
  for (int i = 0; i < n; ++i) {
    cd v = b[size_t(i)];
    for (int k = 0; k < i; ++k) v -= L[size_t(i) * n + k] * b[size_t(k)];
    b[size_t(i)] = v / L[size_t(i) * n + i].real();
  }
}

void bwd(const std::vector<cd>& L, int n, std::vector<cd>& b) {  // L^H x = b
  for (int i = n - 1; i >= 0; --i) {
    cd v = b[size_t(i)];
    for (int k = i + 1; k < n; ++k) v -= std::conj(L[size_t(k) * n + i]) * b[size_t(k)];
    b[size_t(i)] = v / L[size_t(i) * n + i].real();
  }
}

struct GpIn {
  std::vector<double> t;   // symbols
  std::vector<cd> y;
  std::vector<double> v;   // measurement variance
  double P = 1;
};

inline cd kern(double dt_sym, double P, double sigma_hz, double f0_hz, double rate) {
  const double tau = dt_sym / rate;
  return std::polar(P * std::exp(-2.0 * kPi * kPi * sigma_hz * sigma_hz * tau * tau), 2.0 * kPi * f0_hz * tau);
}

// Marginal log-likelihood (up to a constant) of the path gains, and the factorisation.
bool gp_factor(const GpIn& g, double sigma_hz, double f0_hz, double kappa, double rate, std::vector<cd>& L, double& loglik) {
  const int m = int(g.t.size());
  L.assign(size_t(m) * m, cd(0));
  for (int i = 0; i < m; ++i)
    for (int j = 0; j <= i; ++j) {
      cd k = kern(g.t[size_t(i)] - g.t[size_t(j)], g.P, sigma_hz, f0_hz, rate);
      if (i == j) k += kappa * g.v[size_t(i)] + 1e-5 * g.P;
      L[size_t(i) * m + j] = k;
    }
  if (!chol(L, m)) return false;
  std::vector<cd> z = g.y;
  fwd(L, m, z);
  double q = 0, ld = 0;
  for (int i = 0; i < m; ++i) {
    q += std::norm(z[size_t(i)]);
    ld += 2.0 * std::log(L[size_t(i) * m + i].real());
  }
  loglik = -q - ld;
  return true;
}

}  // namespace

double rc_pulse(double x) { return pulse(x); }

void ParamChannel::delays(double k, double* d) const {
  if (win.empty()) {
    d[0] = d[1] = 0;
    return;
  }
  size_t j = 0;
  while (j + 1 < win.size() && win[j + 1].kc <= k) ++j;
  if (k <= win.front().kc || j + 1 >= win.size()) {
    const Win& w = (k <= win.front().kc) ? win.front() : win.back();
    d[0] = w.D[0];
    d[1] = w.D[1];
    return;
  }
  const double t = std::min(1.0, std::max(0.0, (k - win[j].kc) / std::max(1.0, win[j + 1].kc - win[j].kc)));
  for (int p = 0; p < 2; ++p) d[p] = (1 - t) * win[j].D[p] + t * win[j + 1].D[p];
}

void ParamChannel::gains(double k, cd* a, double* pv) const {
  const int m = int(tk.size());
  std::vector<cd> kv(static_cast<size_t>(m));
  for (int p = 0; p < 2; ++p) {
    cd mean(0);
    for (int j = 0; j < m; ++j) {
      kv[size_t(j)] = kern(k - tk[size_t(j)], power[p], sigma_hz, f0_hz, sym_rate);
      mean += kv[size_t(j)] * w[p][size_t(j)];
    }
    fwd(L[p], m, kv);
    double q = 0;
    for (int j = 0; j < m; ++j) q += std::norm(kv[size_t(j)]);
    a[p] = mean;
    pv[p] = std::max(0.0, power[p] - q);
  }
}

void ParamChannel::eval(double k, int base, cd* g, double* extra_var, double* nvar_here) const {
  cd a[2];
  double pv[2], D[2];
  gains(k, a, pv);
  delays(k, D);
  for (int i = 0; i < kTurboNg; ++i) {
    cd acc(0);
    for (int p = 0; p < 2; ++p) acc += a[p] * pulse(double(i - kTurboG + base) - D[p]);
    g[i] = acc;
  }
  if (extra_var) *extra_var = pv[0] + pv[1];
  if (nvar_here) {
    size_t j = 0;
    double best = 1e300;
    for (size_t q = 0; q < win.size(); ++q)
      if (std::fabs(win[q].kc - k) < best) {
        best = std::fabs(win[q].kc - k);
        j = q;
      }
    *nvar_here = win.empty() ? nvar : win[j].nvar;
  }
}

bool fit_param_channel(const std::vector<cf>& r, const std::vector<KnownRun>& runs, const ParamFitOpt& opt, ParamChannel& out) {
  out = ParamChannel();
  out.sym_rate = opt.sym_rate;
  const size_t nr = runs.size();
  if (nr < 3) return false;
  const int W2 = 2 * opt.pulse_half;
  struct Meas {
    double t;
    cd y[2];
    double v[2];
  };
  std::vector<Meas> meas;
  double prevD0 = 0, prevD1 = 0;
  bool have_prev = false;
  for (size_t i0 = 0; i0 < nr; i0 += size_t(opt.win_probes)) {
    size_t i1 = std::min(nr, i0 + size_t(opt.win_probes));
    if (nr - i1 < size_t(opt.win_probes) / 3) i1 = nr;  // no stub window at the end
    DelaySearch ds{r, runs, i0, i1, W2, opt.dlo, opt.dhi};
    double D0, D1, best;
    ds.coarse(D0, D1, best);
    ds.refine(D0, D1, best, 0.5);
    if (have_prev) {
      double E0 = prevD0, E1 = prevD1, b2;
      ds.refine(E0, E1, b2, 1.0);
      if (b2 <= best * 1.02) {
        D0 = E0;
        D1 = E1;
        best = b2;
      }
    }
    if (best > 1e29) continue;
    if (D1 < D0) std::swap(D0, D1);
    prevD0 = D0;
    prevD1 = D1;
    have_prev = true;
    ParamChannel::Win win;
    win.D[0] = D0;
    win.D[1] = D1;
    std::vector<Sol> sols;
    std::vector<int> idx;
    double res = 0;
    int neq = 0;
    double kcs = 0;
    for (size_t i = i0; i < i1; ++i) {
      Acc a;
      accum(r, runs[i], D0, D1, W2, a);
      if (a.neq < 8) continue;
      Sol s = solve2(a);
      sols.push_back(s);
      idx.push_back(int(i));
      res += s.res;
      neq += a.neq;
      kcs += double(runs[i].k) + 0.5 * double(runs[i].s.size() - 1);
    }
    if (sols.empty()) continue;
    const double dof = std::max(4.0, double(neq) - 2.0 * double(sols.size()) - 2.0);
    win.nvar = std::max(res / dof, 1e-6);
    win.neq = neq;
    win.res_per_eq = res / double(neq);
    win.kc = kcs / double(sols.size());
    for (size_t q = 0; q < sols.size(); ++q) {
      const KnownRun& run = runs[size_t(idx[q])];
      Meas m;
      m.t = double(run.k) + 0.5 * double(run.s.size() - 1);
      m.y[0] = sols[q].x0;
      m.y[1] = sols[q].x1;
      m.v[0] = win.nvar * sols[q].inv00;
      m.v[1] = win.nvar * sols[q].inv11;
      meas.push_back(m);
    }
    out.win.push_back(win);
  }
  if (meas.size() < 3 || out.win.empty()) return false;
  // mean noise
  double nv = 0, nn = 0;
  for (auto& w : out.win) {
    nv += w.nvar * w.neq;
    nn += w.neq;
  }
  out.nvar = nv / nn;
  // Doppler model from the gains themselves
  const int m = int(meas.size());
  GpIn gp[2];
  for (int p = 0; p < 2; ++p) {
    gp[p].t.resize(size_t(m));
    gp[p].y.resize(size_t(m));
    gp[p].v.resize(size_t(m));
    double pw = 0, vv = 0;
    for (int i = 0; i < m; ++i) {
      gp[p].t[size_t(i)] = meas[size_t(i)].t;
      gp[p].y[size_t(i)] = meas[size_t(i)].y[p];
      gp[p].v[size_t(i)] = meas[size_t(i)].v[p];
      pw += std::norm(meas[size_t(i)].y[p]);
      vv += meas[size_t(i)].v[p];
    }
    pw /= m;
    vv /= m;
    gp[p].P = std::max(pw - vv, 0.05 * pw) + 1e-9;
    out.power[p] = gp[p].P;
  }
  // mean frequency from the phase of the lag-1 products between probes at the usual spacing
  double f0 = 0;
  {
    std::vector<double> dts;
    for (int i = 0; i + 1 < m; ++i) dts.push_back(meas[size_t(i + 1)].t - meas[size_t(i)].t);
    std::vector<double> sd = dts;
    std::sort(sd.begin(), sd.end());
    const double med = sd[sd.size() / 2];
    cd z(0);
    int cnt = 0;
    for (int i = 0; i + 1 < m; ++i) {
      if (std::fabs(dts[size_t(i)] - med) > 0.1 * med) continue;
      for (int p = 0; p < 2; ++p) z += meas[size_t(i + 1)].y[p] * std::conj(meas[size_t(i)].y[p]);
      ++cnt;
    }
    if (cnt >= 3 && std::abs(z) > 0) f0 = std::arg(z) / (2.0 * kPi * med / opt.sym_rate);
    f0 = std::max(-3.0, std::min(3.0, f0));
  }
  static const double sig_grid[] = {0.1, 0.2, 0.35, 0.6, 1.0, 1.7, 2.8};
  static const double kap_grid[] = {1.0, 2.5, 6.0};
  double best_ll = -1e300, bs = 0.6, bk = 2.5, bf = 0;
  for (double fc : {f0, 0.0}) {
    for (double sg : sig_grid) {
      const double sgv = opt.doppler_hz > 0 ? opt.doppler_hz : sg;
      for (double kp : kap_grid) {
        double ll = 0;
        bool good = true;
        std::vector<cd> L;
        for (int p = 0; p < 2 && good; ++p) {
          double l;
          if (!gp_factor(gp[p], sgv, fc, kp, opt.sym_rate, L, l)) good = false;
          else ll += l;
        }
        if (good && ll > best_ll) {
          best_ll = ll;
          bs = sgv;
          bk = kp;
          bf = fc;
        }
      }
      if (opt.doppler_hz > 0) break;
    }
    if (f0 == 0.0) break;
  }
  if (best_ll < -1e299) return false;
  out.sigma_hz = bs;
  out.f0_hz = bf;
  out.kappa = bk;
  out.tk = gp[0].t;
  for (int p = 0; p < 2; ++p) {
    double l;
    if (!gp_factor(gp[p], bs, bf, bk, opt.sym_rate, out.L[p], l)) return false;
    std::vector<cd> z = gp[p].y;
    fwd(out.L[p], m, z);
    bwd(out.L[p], m, z);
    out.w[p] = z;
    out.ymeas[p] = gp[p].y;
  }
  out.ok = true;
  return true;
}

}  // namespace appc
