// test-only: decode one Appendix C block with the simulator's true channel
#include "appc_rx_t.cpp"
#include "wav.h"
#include "appe_channel.h"
using namespace appc;
using std::vector;

// appe::fading_gains, only the samples [a,b)
static vector<cd> gains(size_t n, int fs, double d_hz, appe::Rng& rng, size_t a, size_t b) {
  double R = 128.0 * d_hz, tau = std::sqrt(std::log(100.0)) / (appe::kPi * d_hz);
  int L = int(std::ceil(tau * R));
  vector<double> f(2 * L + 1); double e = 0;
  for (int k = -L; k <= L; k++) { double t = k / R; f[k + L] = std::exp(-appe::kPi * appe::kPi * t * t * d_hz * d_hz); e += f[k + L] * f[k + L]; }
  for (auto& v : f) v /= std::sqrt(e);
  size_t m = size_t(std::ceil(double(n) * R / fs)) + 4;
  vector<cd> w(m + 2 * L); for (auto& v : w) v = rng.cnormal();
  vector<cd> c(m);
  for (size_t i = 0; i < m; i++) { cd acc = 0; for (int k = 0; k <= 2 * L; k++) acc += f[k] * w[i + k]; c[i] = acc; }
  vector<cd> g(b - a);
  for (size_t s = a; s < b; s++) {
    double tc = double(s) * R / fs + 1.0; size_t i = size_t(tc); double u = tc - double(i);
    cd p0 = c[i - 1], p1 = c[i], p2 = c[i + 1], p3 = c[i + 2];
    g[s - a] = p1 + 0.5 * u * (p2 - p0 + u * (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3 + u * (3.0 * (p1 - p2) + p3 - p0)));
  }
  return g;
}
static vector<uint8_t> slurp(const char* p) {
  std::FILE* f = std::fopen(p, "rb"); if (!f) { perror(p); exit(2); }
  vector<uint8_t> v; int c; while ((c = std::fgetc(f)) != EOF) v.push_back(uint8_t(c)); std::fclose(f); return v;
}
static Wav load_wav(const std::string& p) { Wav w; std::string err; if (!read_wav(p, w, &err)) { fprintf(stderr, "%s: %s\n", p.c_str(), err.c_str()); exit(2); } return w; }

int main(int argc, char** argv) {
  if (std::string(argv[1]) == "dump") {
    Wav w = load_wav(argv[2]);
    decode_audio(w.samples, w.rate, RxConfig());
    return 0;
  }
  // run STATE SIGWAV RXWAV SENT [variant ...]
  std::FILE* f = std::fopen(argv[2], "rb"); if (!f) return 2;
  Mode m; long k_sync, start2; int ref_off, vB; double gain, hard; size_t f0; vector<cf> r;
  rd(f, m); rd(f, k_sync); rd(f, ref_off); rd(f, start2); rd(f, gain); rd(f, f0); rd(f, vB); rd(f, hard); rv(f, r);
  SecondPass P(r, m, k_sync, ref_off, false, RxConfig().cubic_interp, RxConfig().recentre);
  uint64_t n; rd(f, n); P.frames.resize(n);
  for (auto& fr : P.frames) { FR_IO(rv, rd) }
  rd(f, n); P.est.resize(n);
  for (auto& c : P.est) { rd(f, c.base); rv(f, c.g); rd(f, c.nvar); rd(f, c.kc); rd(f, c.ok); }
  std::fclose(f);
  const int fpb = intlv_frames(m.intlv), bps = bits_per_symbol(m.rate), nbits = info_bits_per_block(m);
  auto sent = slurp(argv[5]);
  auto sbits = bytes_to_bits(sent, false);
  const size_t blk = f0 / fpb;
  vector<uint8_t> want(sbits.begin() + blk * nbits, sbits.begin() + (blk + 1) * nbits);
  TxConfig tc; tc.mode = m;
  auto sym = tx_symbols(tc, sent);

  // ---- truth ----
  Wav sig = load_wav(argv[3]), rxw = load_wav(argv[4]);
  const size_t N = sig.samples.size();
  const long kfirst = P.frames[f0 - 9].k0, klast = std::min<long>(P.frames.back().k0 + kDataLen + 100, P.frames[f0 + fpb + 1].k0 + 400);
  const long rlo = 2 * kfirst - 100, rhi = std::min<long>(long(r.size()) - 1, 2 * klast + 100);
  const long A = start2 + 2 * rlo - 2000, B = std::min<long>(long(N), start2 + 2 * rhi + 2000);
  const auto taps = rrc_taps(kSps, 0.35, 8);
  auto front = [&](const vector<float>& x, long delay) {
    vector<float> w(size_t(B - A), 0.f);
    for (long i = A; i < B; ++i) if (i - delay >= 0) w[size_t(i - A)] = x[size_t(i - delay)];
    return fir_same(mix_audio(w, A), taps);
  };
  const long L1 = std::lround(2e-3 * 9600);
  vector<cf> bbp[2] = {front(sig.samples, 0), front(sig.samples, L1)};
  vector<cf> bb = front(rxw.samples, 0);
  vector<cd> gp[2];
  const uint64_t seed = 113;
  for (int p = 0; p < 2; ++p) { appe::Rng rng(seed, 100 + p); gp[p] = gains(N, 9600, 1.0, rng, size_t(A), size_t(B)); }
  auto idx_of = [&](long i) { return start2 + 2 * i; };
  auto clean = [&](long idx) { return (gp[0][size_t(idx - A)] * cd(bbp[0][size_t(idx - A)]) + gp[1][size_t(idx - A)] * cd(bbp[1][size_t(idx - A)])) * std::sqrt(0.5); };
  double num = 0, den = 0;
  for (long i = rlo; i < rhi; ++i) { long x = idx_of(i); cd c = clean(x); num += std::real(cd(bb[size_t(x - A)]) * std::conj(c)); den += std::norm(c); }
  const double gout = num / den;
  double pres = 0, pclean = 0;
  for (long i = rlo; i < rhi; ++i) { long x = idx_of(i); cd c = gout * clean(x); pres += std::norm(cd(bb[size_t(x - A)]) - c); pclean += std::norm(c); }
  printf("truth check: out gain %.4f, residual/clean %.2f dB (31 dB in 3 kHz expected)\n", gout, 10 * log10(pres / pclean));
  // receiver rotation r = rot * bb
  vector<cd> rot(r.size(), cd(0));
  for (long i = rlo; i < rhi; ++i) {
    cd s(0); double e = 0;
    for (long j = i - 8; j <= i + 8; ++j) { cd b = cd(bb[size_t(idx_of(j) - A)]); s += cd(r[size_t(j)]) * std::conj(b); e += std::norm(b); }
    rot[size_t(i)] = s / e;
  }
  { double a = 0, b = 0; for (long i = rlo; i < rhi; ++i) { cd v = rot[size_t(i)] * cd(bb[size_t(idx_of(i) - A)]); a += std::norm(v - cd(r[size_t(i)])); b += std::norm(cd(r[size_t(i)])); }
    printf("rotation check: |r - rot bb|^2/|r|^2 %.1f dB, |rot| %.4f (1/gain %.4f), carrier phase deg at block start/mid/end %.1f %.1f %.1f\n", 10 * log10(a / b), std::abs(rot[size_t((rlo + rhi) / 2)]), 1 / gain,
      std::arg(rot[size_t(2 * P.frames[f0].k0)]) * 180 / M_PI, std::arg(rot[size_t(2 * P.frames[f0 + 36].k0)]) * 180 / M_PI, std::arg(rot[size_t(2 * P.frames[f0 + 71].k0)]) * 180 / M_PI); }
  // static path responses on the receiver's grid
  constexpr int LO = -40, HI = 60, NL = HI - LO + 1;
  vector<cd> h[2];
  auto symat = [&](long k) { long t = k - k_sync; return (t >= 0 && t < long(sym.size())) ? cd(sym[size_t(t)]) : cd(0); };
  for (int p = 0; p < 2; ++p) {
    vector<cd> AtA(NL * NL, cd(0)), Atb(NL, cd(0));
    const long i0 = 2 * P.frames[f0].k0, i1 = i0 + 6000;
    auto row = [&](long i, vector<std::pair<int, cd>>& v) { v.clear(); for (int l = LO; l <= HI; ++l) if (((i - l) & 1) == 0) v.push_back({l - LO, symat((i - l) / 2)}); };
    vector<std::pair<int, cd>> v;
    for (long i = i0; i < i1; ++i) { row(i, v); cd y = bbp[p][size_t(idx_of(i) - A)]; for (auto& a : v) { Atb[a.first] += std::conj(a.second) * y; for (auto& b : v) AtA[size_t(a.first) * NL + b.first] += std::conj(a.second) * b.second; } }
    for (int l = 0; l < NL; ++l) AtA[size_t(l) * NL + l] += 1e-9;
    if (!solve_hpd(AtA, Atb, NL)) return 3;
    h[p] = Atb;
    double res = 0, pw = 0; for (long i = i0; i < i1; ++i) { row(i, v); cd y = bbp[p][size_t(idx_of(i) - A)], e = 0; for (auto& a : v) e += a.second * h[p][a.first]; res += std::norm(y - e); pw += std::norm(y); }
    double et = 0, ec = 0, c = 0; for (int l = 0; l < NL; ++l) { double e = std::norm(h[p][l]); et += e; c += e * (l + LO); }
    printf("path %d response: fit residual %.1f dB, centroid lag %.2f T/2\n", p, 10 * log10(res / pw), c / et);
  }
  auto hat = [&](int p, int l) { return (l >= LO && l <= HI) ? h[p][size_t(l - LO)] : cd(0); };
  auto path_a = [&](int p, long n) { return gp[p][size_t(idx_of(n) - A)] * std::sqrt(0.5); };
  auto true_g = [&](double kc, int base) {
    long n = std::lround(2 * kc) + base;
    vector<cd> g(kNg);
    for (int i = 0; i < kNg; ++i) g[size_t(i)] = rot[size_t(n)] * gout * (path_a(0, n) * hat(0, base + i - kG) + path_a(1, n) * hat(1, base + i - kG));
    return g;
  };
  // share of the true channel's energy outside the receiver's 29 taps, and the true noise
  auto frame_noise = [&](size_t j, double& nz, double& trunc) {
    const FrameRec& fr = P.frames[j];
    double a = 0, b = 0; long c = 0;
    for (long i = 2 * fr.k0 + fr.base; i < 2 * (fr.k0 + kDataLen) + fr.base; ++i, ++c) {
      a += std::norm(rot[size_t(i)] * (cd(bb[size_t(idx_of(i) - A)]) - gout * clean(idx_of(i))));
      auto g = true_g((i - fr.base) / 2.0, fr.base);
      cd pred(0); for (int t = 0; t < kNg; ++t) { long q = i - fr.base - (t - kG); if (!(q & 1)) pred += g[size_t(t)] * symat(q / 2); }
      b += std::norm(cd(r[size_t(i)]) - pred);
    }
    nz = a / c; trunc = b / c;
  };
  vector<double> nz(fpb), nzt(fpb);
  double nzm = 0, nztm = 0;
  for (int fi = 0; fi < fpb; ++fi) { frame_noise(f0 + fi, nz[fi], nzt[fi]); nzm += nz[fi] / fpb; nztm += nzt[fi] / fpb; }
  printf("block noise per T/2 sample: true noise %.5g, true noise + 29-tap truncation %.5g\n", nzm, nztm);

  // ---- experiments ----
  const vector<Cir> est0 = P.est;
  vector<vector<cd>> dec0; for (auto& fr : P.frames) dec0.push_back(fr.dec);
  const vector<cf> r0 = r;
  bool per = false; std::string name; bool table = false; vector<char> seen(fpb, 0); bool tg = false, tn = false, report = false; int tseg = 8; int ncall = 0;
  g_segov = [&](int fi, const FrameRec& fr, SisoEqIn& q) {
    const int sl = tg ? tseg : q.seglen;
    vector<TurboSeg> out;
    for (int s0 = 0, s = 0; s0 < kDataLen; s0 += sl, ++s) {
      TurboSeg sg;
      const double kc = fr.k0 + s0 + sl / 2.0;
      const size_t rs = std::min<size_t>(q.seg.size() - 1, size_t((s0 + sl / 2) / q.seglen));
      sg.g = tg ? true_g(kc, fr.base) : q.seg[rs].g;
      sg.nvar = tn ? nzt[fi] : q.seg[rs].nvar;
      out.push_back(std::move(sg));
    }
    if (table && !tg && !seen[fi]) {
      seen[fi] = 1;
      double err = 0, pw = 0, nvr = 0, resid = 0; cd cc = 0, a0 = 0, a1 = 0, t0 = 0, t1 = 0;
      for (size_t s = 0; s < out.size(); ++s) {
        const double kc = fr.k0 + s * sl + sl / 2.0; const long n = std::lround(2 * kc) + fr.base;
        auto g = true_g(kc, fr.base);
        cd m00 = 0, m01 = 0, m11 = 0, b0 = 0, b1 = 0; vector<cd> u(kNg), v(kNg);
        for (int i = 0; i < kNg; ++i) {
          const cd e = out[s].g[i]; err += std::norm(e - g[i]); pw += std::norm(g[i]); cc += e * std::conj(g[i]);
          u[i] = rot[n] * gout * hat(0, fr.base + i - kG) * std::sqrt(0.5); v[i] = rot[n] * gout * hat(1, fr.base + i - kG) * std::sqrt(0.5);
          m00 += std::conj(u[i]) * u[i]; m01 += std::conj(u[i]) * v[i]; m11 += std::conj(v[i]) * v[i]; b0 += std::conj(u[i]) * e; b1 += std::conj(v[i]) * e;
        }
        const cd det = m00 * m11 - m01 * std::conj(m01), x = (b0 * m11 - m01 * b1) / det, y = (m00 * b1 - std::conj(m01) * b0) / det;
        for (int i = 0; i < kNg; ++i) resid += std::norm(out[s].g[i] - x * u[i] - y * v[i]);
        const double w = 1.0 / out.size(); a0 += w * std::abs(x); a1 += w * std::abs(y);
        t0 += w * std::abs(path_a(0, n)) * std::sqrt(2.0); t1 += w * std::abs(path_a(1, n)) * std::sqrt(2.0);
        nvr += w * out[s].nvar;
      }
      // Gaussian-input SNR of an ideal DFE for the true channel (flat over the symbol band)
      double mi = 0, mfb = 0; const long n = 2 * fr.k0 + kDataLen + fr.base;
      const double p0 = std::abs(path_a(0, n)), p1 = std::abs(path_a(1, n)), dphi = std::arg(path_a(1, n) / path_a(0, n));
      const double es = std::pow(10.0, 3.197);
      for (int k = 0; k < 256; ++k) {
        const double f = -1200 + 2400 * (k + 0.5) / 256;
        const double S = es * std::norm(p0 + std::polar(p1, dphi - 2 * M_PI * f * 19 / 9600.0));
        mi += std::log2(1 + S) / 256; mfb += S / 256;
      }
      printf("F %2d true %6.1f %6.1f est %6.1f %6.1f chanerr %6.1f dB offmodel %6.1f phase %5.1f deg nvar est/true %.2f base %d dpb %d slip %d dfe %4.1f mfb %4.1f\n", fi,
             20 * log10(std::abs(t0)), 20 * log10(std::abs(t1)), 20 * log10(std::abs(a0)), 20 * log10(std::abs(a1)), 10 * log10(err / pw), 10 * log10(resid / pw + 1e-12), std::arg(cc) * 180 / M_PI,
             nvr / nzt[fi], fr.base, fr.pbase - fr.base, int(fr.slipped), 10 * log10(std::pow(2.0, mi) - 1), 10 * log10(mfb));
    }
    q.seg = std::move(out); q.seglen = sl;
  };
  vector<uint8_t> prev;
  g_round = [&](int it, const vector<uint8_t>& bits, const vector<float>& le, const vector<float>&) {
    long e = 0, fl = 0; for (size_t i = 0; i < bits.size(); ++i) { e += bits[i] != want[i]; if (!prev.empty()) fl += bits[i] != prev[i]; }
    double ab = 0; for (float x : le) ab += std::fabs(x);
    if (report) printf("  round %2d errors %6ld changed %6ld mean|Le| %.3f\n", it, e, fl, ab / le.size());
    prev = bits;
    if (per) {
      auto c = interleave(conv_encode_tb_r34(want, variant_fec(vB)), intlv_increment(m));
      printf("  r%02d coded-bit error %% by frame:", it);
      for (int fi = 0; fi < fpb; ++fi) { int e2 = 0; for (int i = fi * kDataLen * bps; i < (fi + 1) * kDataLen * bps; ++i) e2 += (le[i] < 0) != (c[i] != 0); printf(" %d", (100 * e2 + kDataLen * bps / 2) / (kDataLen * bps)); }
      printf("\n");
    }
  };
  for (int a = 6; a < argc; ++a) {
    // variant: name[,iters=N,scale=X,reest=N,seg=N,noise=DB,retry=0,pseg=N,report]
    std::string v = argv[a]; std::string kind = v.substr(0, v.find(','));
    RxConfig cfg; cfg.turbo_param_retry = 0.01; report = false; per = false; tseg = 8; double ndb = 0; bool full = false;
    for (size_t pos = v.find(','); pos != std::string::npos; pos = v.find(',', pos + 1)) {
      std::string o = v.substr(pos + 1, v.find(',', pos + 1) - pos - 1); auto eq = o.find('=');
      std::string key = o.substr(0, eq); double val = eq == std::string::npos ? 1 : atof(o.c_str() + eq + 1);
      if (key == "iters") cfg.turbo_iters = int(val); else if (key == "scale") cfg.turbo_ext_scale = val; else if (key == "reest") cfg.turbo_reest = int(val);
      else if (key == "seg") tseg = int(val); else if (key == "noise") ndb = val; else if (key == "report") report = true; else if (key == "pseg") cfg.turbo_param_seg = int(val);
      else if (key == "noparam") cfg.turbo_param = false; else if (key == "full") full = true; else if (key == "table") table = true; else if (key == "per") per = true; else { fprintf(stderr, "bad option %s\n", key.c_str()); return 2; }
    }
    tg = kind == "truth" || kind == "trueg"; tn = kind == "truth" || kind == "truen";
    P.est = est0; for (size_t j = 0; j < P.frames.size(); ++j) P.frames[j].dec = dec0[j];
    r = r0;
    if (ndb != 0) {  // noise scaled by ndb dB (turbo input only: the hard path and first estimates stay)
      const double al = std::pow(10.0, ndb / 20);
      for (long i = rlo; i < rhi; ++i) r[size_t(i)] = cf(cd(r0[size_t(i)]) + (al - 1) * rot[size_t(i)] * (cd(bb[size_t(idx_of(i) - A)]) - gout * clean(idx_of(i))));
    }
    vector<double> nzsave = nzt; for (auto& x : nzt) x = x * std::pow(10.0, ndb / 10);
    prev.clear();
    bool used = false;
    if (report) printf("[%s]\n", v.c_str());
    BlockDecode d = full ? P.turbo_block(m, f0, vB, cfg, used) : P.turbo_block_once(m, f0, vB, cfg, used);
    nzt = nzsave;
    long e = 0; for (size_t i = 0; i < d.bits.size(); ++i) e += d.bits[i] != want[i];
    printf("%-48s info bit errors %6ld  raw %.4f soft %.5f\n", v.c_str(), e, d.raw_ber, d.soft_ber);
    fflush(stdout);
  }
  return 0;
}
