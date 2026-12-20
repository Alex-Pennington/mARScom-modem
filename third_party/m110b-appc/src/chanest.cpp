#include "chanest.h"

#include <algorithm>
#include <cmath>

namespace appc {

namespace {

constexpr int kNg = kTurboNg;
constexpr int kG = kTurboG;

// cubic B-spline weights of the four control points j0..j0+3 at fraction t
inline void bspline_w(double t, double w[4]) {
  const double t2 = t * t, t3 = t2 * t;
  w[0] = (1 - t) * (1 - t) * (1 - t) / 6.0;
  w[1] = (3 * t3 - 6 * t2 + 4) / 6.0;
  w[2] = (-3 * t3 + 3 * t2 + 3 * t + 1) / 6.0;
  w[3] = t3 / 6.0;
}

// Lower band Cholesky, A (n x (bw+1), A[i*(bw+1) + (i-j)] holds element (i, j), i-j in 0..bw).
bool band_chol(std::vector<cd>& A, int n, int bw) {
  const size_t W = size_t(bw) + 1;
  for (int j = 0; j < n; ++j) {
    double d = A[size_t(j) * W].real();
    const int k0 = std::max(0, j - bw);
    for (int k = k0; k < j; ++k) d -= std::norm(A[size_t(j) * W + size_t(j - k)]);
    if (!(d > 1e-12)) return false;
    d = std::sqrt(d);
    A[size_t(j) * W] = cd(d);
    const int i1 = std::min(n - 1, j + bw);
    for (int i = j + 1; i <= i1; ++i) {
      cd v = A[size_t(i) * W + size_t(i - j)];
      const int kk0 = std::max(0, i - bw);
      for (int k = std::max(kk0, k0); k < j; ++k)
        v -= A[size_t(i) * W + size_t(i - k)] * std::conj(A[size_t(j) * W + size_t(j - k)]);
      A[size_t(i) * W + size_t(i - j)] = v / d;
    }
  }
  return true;
}

void band_solve(const std::vector<cd>& A, int n, int bw, std::vector<cd>& b) {
  const size_t W = size_t(bw) + 1;
  for (int i = 0; i < n; ++i) {
    cd v = b[size_t(i)];
    for (int k = std::max(0, i - bw); k < i; ++k) v -= A[size_t(i) * W + size_t(i - k)] * b[size_t(k)];
    b[size_t(i)] = v / A[size_t(i) * W].real();
  }
  for (int i = n - 1; i >= 0; --i) {
    cd v = b[size_t(i)];
    const int k1 = std::min(n - 1, i + bw);
    for (int k = i + 1; k <= k1; ++k) v -= std::conj(A[size_t(k) * W + size_t(k - i)]) * b[size_t(k)];
    b[size_t(i)] = v / A[size_t(i) * W].real();
  }
}

}  // namespace

void SplineChannel::eval(double k, cd* g, int shift) const {
  for (int i = 0; i < kNg; ++i) g[i] = cd(0);
  if (!ok) return;
  double u = (k - double(ka)) / double(knot);
  u = std::min(std::max(u, 0.0), double(nk - 3) - 1e-9);
  const int j0 = int(std::floor(u));
  double w[4];
  bspline_w(u - j0, w);
  for (int q = 0; q < 4; ++q) {
    const cd* cp = &c[size_t(j0 + q) * size_t(kNg)];
    for (int i = 0; i < kNg; ++i) {
      const int m = i + shift;
      if (m >= 0 && m < kNg) g[i] += w[q] * cp[m];
    }
  }
}

SplineChannel fit_spline_channel(const std::vector<cf>& r, int base, long ka, const std::vector<cd>& mean,
                                 const std::vector<float>& var, const std::vector<uint8_t>& use,
                                 const SplineFit& opt) {
  SplineChannel out;
  out.base = base;
  out.ka = ka;
  out.kb = ka + long(mean.size());
  out.knot = opt.knot;
  const long len = long(mean.size());
  if (len < 4 * long(opt.knot) || var.size() != mean.size() || use.size() != mean.size()) return out;
  out.nk = int((len - 1) / opt.knot) + 4;
  const int n = out.nk * kNg;
  const int bw = 4 * kNg - 1;
  const size_t W = size_t(bw) + 1;
  std::vector<cd> A(size_t(n) * W, cd(0)), b(size_t(n), cd(0));

  struct Ent {
    int col;
    cd v;
  };
  std::vector<Ent> row;
  row.reserve(size_t(kNg) * 4);
  // per symbol: first control point and weights
  std::vector<int> sjk(static_cast<size_t>(len));
  std::vector<float> swt(static_cast<size_t>(len) * 4);
  for (long i = 0; i < len; ++i) {
    const double u = double(i) / double(opt.knot);
    const int j0 = int(std::floor(u));
    double w[4];
    bspline_w(u - j0, w);
    sjk[size_t(i)] = j0;
    for (int q = 0; q < 4; ++q) swt[size_t(i) * 4 + size_t(q)] = float(w[q]);
  }
  const long nlo = 2 * ka + base + kG, nhi = 2 * (ka + len - 1) + base - kG;
  long neq = 0;
  for (long nn = nlo; nn <= nhi; ++nn) {
    if (nn < 0 || nn >= long(r.size())) continue;
    row.clear();
    bool good = true;
    double vsum = 0;
    for (int i = 0; i < kNg; ++i) {
      const long t = nn - base - (i - kG);  // = 2k
      if (t & 1) continue;
      const long k = t / 2 - ka;
      if (k < 0 || k >= len || !use[size_t(k)]) {
        good = false;
        break;
      }
      const cd s = mean[size_t(k)];
      vsum += var[size_t(k)];
      for (int q = 0; q < 4; ++q) row.push_back({(sjk[size_t(k)] + q) * kNg + i, s * double(swt[size_t(k) * 4 + size_t(q)])});
    }
    if (!good) continue;
    ++neq;
    const cd rv(r[size_t(nn)]);
    for (const Ent& a : row) {
      b[size_t(a.col)] += std::conj(a.v) * rv;
      for (const Ent& c2 : row) {
        const int d = a.col - c2.col;
        if (d < 0 || d > bw) continue;
        A[size_t(a.col) * W + size_t(d)] += std::conj(a.v) * c2.v;
      }
    }
    // symbol uncertainty: E|sum_k s_k g_k|^2 = |sum mu g|^2 + sum_k var_k |g_k|^2 (per tap, diagonal in i)
    if (vsum > 0) {
      for (int i = 0; i < kNg; ++i) {
        const long t = nn - base - (i - kG);
        if (t & 1) continue;
        const long k = t / 2 - ka;
        const double v = var[size_t(k)];
        if (v <= 0) continue;
        for (int q1 = 0; q1 < 4; ++q1)
          for (int q2 = 0; q2 <= q1; ++q2) {
            const int c1 = (sjk[size_t(k)] + q1) * kNg + i, c2 = (sjk[size_t(k)] + q2) * kNg + i;
            A[size_t(c1) * W + size_t(c1 - c2)] +=
                v * double(swt[size_t(k) * 4 + size_t(q1)]) * double(swt[size_t(k) * 4 + size_t(q2)]);
          }
      }
    }
  }
  if (neq < 4 * kNg) return out;
  double dsum = 0;
  for (int i = 0; i < n; ++i) dsum += A[size_t(i) * W].real();
  const double lam = opt.ridge * dsum / double(n);
  for (int i = 0; i < n; ++i) A[size_t(i) * W] += lam;
  if (opt.smooth > 0) {
    const double mu = opt.smooth * dsum / double(n);
    // penalty mu |c_{j-1} - 2 c_j + c_{j+1}|^2 per tap
    for (int j = 1; j + 1 < out.nk; ++j)
      for (int i = 0; i < kNg; ++i) {
        const int cc[3] = {(j - 1) * kNg + i, j * kNg + i, (j + 1) * kNg + i};
        const double wv[3] = {1, -2, 1};
        for (int a = 0; a < 3; ++a)
          for (int c2 = 0; c2 <= a; ++c2) A[size_t(cc[a]) * W + size_t(cc[a] - cc[c2])] += mu * wv[a] * wv[c2];
      }
  }
  // keep a copy of the right side for the residual
  std::vector<cd> x = b;
  if (!band_chol(A, n, bw)) return out;
  band_solve(A, n, bw, x);
  out.c = x;
  out.ok = true;
  // residual variance per T/2 sample (the model's own symbols only)
  double res = 0;
  long cnt = 0;
  std::vector<cd> g(kNg);
  for (long nn = nlo; nn <= nhi; nn += 1) {
    if (nn < 0 || nn >= long(r.size())) continue;
    cd p(0);
    bool good = true;
    for (int i = 0; i < kNg && good; ++i) {
      const long t = nn - base - (i - kG);
      if (t & 1) continue;
      const long k = t / 2 - ka;
      if (k < 0 || k >= len || !use[size_t(k)]) {
        good = false;
        break;
      }
      const double u = double(k) / double(opt.knot);
      const int j0 = int(std::floor(u));
      double w[4];
      bspline_w(u - j0, w);
      cd gi(0);
      for (int q = 0; q < 4; ++q) gi += w[q] * x[size_t(j0 + q) * kNg + size_t(i)];
      p += gi * mean[size_t(k)];
    }
    if (!good) continue;
    res += std::norm(cd(r[size_t(nn)]) - p);
    ++cnt;
  }
  out.nvar = std::max(res / double(std::max<long>(cnt, 1)), 1e-5);
  return out;
}

}  // namespace appc
