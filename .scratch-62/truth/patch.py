from pathlib import Path
s=Path("third_party/m110b-appc/src/appc_rx.cpp").read_text()
def rep(a,b,c=1):
    global s
    assert s.count(a)==c,(a,s.count(a))
    s=s.replace(a,b)
# hooks
rep("// Each equalizer pass stays two frames behind its input","""// TEMP hooks
std::function<void(int, const FrameRec&, SisoEqIn&)> g_segov;
std::function<void(int, const std::vector<uint8_t>&, const std::vector<float>&, const std::vector<float>&)> g_round;
std::function<void(const char*, const std::vector<int>&)> g_info;

// Each equalizer pass stays two frames behind its input""")
rep("""    equalize_all(false);
    if (cfg.turbo_reest > 0) {""","""    if (g_info) g_info("pc_of", pc_of);
    if (g_segov) for (int f = 0; f < fpb; ++f) if (act[size_t(f)]) g_segov(f, frames[f0 + size_t(f)], in[size_t(f)]);
    equalize_all(false);
    if (cfg.turbo_reest > 0) {""")
rep("""        if (cfg.turbo_block_chan) fit_block();
    };""","""        if (cfg.turbo_block_chan) fit_block();
        if (g_segov) for (int f = 0; f < fpb; ++f) if (act[size_t(f)]) g_segov(f, frames[f0 + size_t(f)], in[size_t(f)]);
    };""")
rep("      const bool same = it > 0 && dec.bits == prev;\n","""      const bool same = it > 0 && dec.bits == prev;
      if (g_round) g_round(it, dec.bits, le, la);
""")
rep(" private:\n  void estimate(size_t p, bool redo = false) {"," public:\n  void estimate(size_t p, bool redo = false) {")
# dump at the wanted block
rep("""        if (cfg.turbo_iters > 0 && vB >= 0 && m.rate != Rate::R12800 && bd.raw_ber >= cfg.turbo_min_raw_ber) {""",
"""        if (const char* dp = std::getenv("APPC_STATE")) {
          if (bi == size_t(std::atoi(std::getenv("APPC_BLOCK")))) {
            dump_state(dp, passes.back(), r, m, k_sync, int(ref_off), start2, gain, f0, vB, bd.raw_ber);
            std::fprintf(stderr, "state dumped, hard raw %.4f\\n", bd.raw_ber);
            std::exit(0);
          }
        }
        if (cfg.turbo_iters > 0 && vB >= 0 && m.rate != Rate::R12800 && bd.raw_ber >= cfg.turbo_min_raw_ber) {""")
# serialisation
rep("// Share of the input energy over one block","""template <class T> void wr(std::FILE* f, const T& v) { std::fwrite(&v, sizeof v, 1, f); }
template <class T> void rd(std::FILE* f, T& v) { if (std::fread(&v, sizeof v, 1, f) != 1) std::exit(9); }
template <class T> void wv(std::FILE* f, const std::vector<T>& v) { uint64_t n = v.size(); wr(f, n); if (n) std::fwrite(v.data(), sizeof(T), n, f); }
template <class T> void rv(std::FILE* f, std::vector<T>& v) { uint64_t n; rd(f, n); v.resize(n); if (n && std::fread(v.data(), sizeof(T), n, f) != n) std::exit(9); }
#define FR_IO(V, S) V(f, fr.y); S(f, fr.sigma2); V(f, fr.s2); S(f, fr.k0); S(f, fr.base); V(f, fr.dec); S(f, fr.lost); S(f, fr.pk); S(f, fr.pbase); V(f, fr.probe); V(f, fr.erased); S(f, fr.slipped);
void dump_state(const char* path, SecondPass& p, const std::vector<cf>& r, const Mode& m, long k_sync, int ref_off, long start2, double gain, size_t f0, int vB, double hard) {
  std::FILE* f = std::fopen(path, "wb");
  wr(f, m); wr(f, k_sync); wr(f, ref_off); wr(f, start2); wr(f, gain); wr(f, f0); wr(f, vB); wr(f, hard);
  wv(f, r);
  uint64_t n = p.frames.size(); wr(f, n);
  for (auto& fr : p.frames) { FR_IO(wv, wr) }
  n = p.est.size(); wr(f, n);
  for (auto& c : p.est) { wr(f, c.base); wv(f, c.g); wr(f, c.nvar); wr(f, c.kc); wr(f, c.ok); }
  std::fclose(f);
}

// Share of the input energy over one block""")
rep('#include <map>\n','#include <map>\n#include <functional>\n')
# dump_state is used inside decode_baseband, defined later in the file: fine
Path("build/truth/appc_rx_t.cpp").write_text(s)
