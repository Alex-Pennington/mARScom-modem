from pathlib import Path
s=Path("third_party/m110b-appc/src/appc_rx.cpp").read_text()
def rep(a,b,c=1):
    global s
    assert s.count(a)==c,(a,s.count(a))
    s=s.replace(a,b)
rep('#include <cstdlib>\n\nnamespace appc {','#include <cstdlib>\n#include <ctime>\n\nnamespace appc {')
rep(" private:\n  void estimate(size_t p, bool redo = false) {"," public:\n  void estimate(size_t p, bool redo = false) {")
rep("""          bool used = false;
          BlockDecode tb = passes.back().turbo_block(m, f0, vB, cfg, used);""","""          bool used = false;
          SecondPass& P = passes.back();
          const char* xlog = std::getenv("APPC_XLOG");  // TEMP experiment
          std::vector<Cir> pre_est; std::vector<std::vector<cd>> pre_dec;
          if (xlog) { pre_est = P.est; for (auto& fr : P.frames) pre_dec.push_back(fr.dec); }
          auto cpu = [] { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return t.tv_sec + 1e-9 * t.tv_nsec; };
          double t0 = cpu();
          BlockDecode tb = P.turbo_block(m, f0, vB, cfg, used);
          if (xlog) {
            const double today_s = cpu() - t0;
            const BlockDecode& fin = (used && tb.raw_ber < bd.raw_ber) ? tb : bd;
            std::FILE* f = std::fopen(xlog, "ab");
            double s2 = 0; int lost = 0, er = 0;
            for (int i = 0; i < fpb; ++i) { s2 += P.frames[f0 + size_t(i)].sigma2 / fpb; lost += P.frames[f0 + size_t(i)].lost; }
            er = count_erased(P.frames, f0, fpb);
            auto put = [&](const char* tag, double sc, int param, double raw, double secs, const std::vector<uint8_t>& bits) {
              std::fprintf(f, "%s %zu %g %d %.6f %.3f %zu %.6f %.5f %d %d\\n", tag, bi, sc, param, raw, secs, bits.size(), bd.raw_ber, s2, lost, er);
              std::fwrite(bits.data(), 1, bits.size(), f);
            };
            put("today", 0.5, -1, fin.raw_ber, today_s, fin.bits);
            if (used && std::min(bd.raw_ber, tb.raw_ber) > 0.01 && !tb.settled) {
              const std::vector<Cir> now_est = P.est; std::vector<std::vector<cd>> now_dec; for (auto& fr : P.frames) now_dec.push_back(fr.dec);
              for (double sc : {0.1, 0.2, 0.3}) for (int param = 1; param >= 0; --param) {
                P.est = pre_est; for (size_t j = 0; j < P.frames.size(); ++j) P.frames[j].dec = pre_dec[j];
                RxConfig c2 = cfg; c2.turbo_ext_scale = sc; c2.turbo_param = param != 0; bool u2 = false;
                double t1 = cpu();
                BlockDecode x = P.turbo_block_once(m, f0, vB, c2, u2);
                put("try", sc, param, x.raw_ber, cpu() - t1, x.bits);
              }
              P.est = now_est; for (size_t j = 0; j < P.frames.size(); ++j) P.frames[j].dec = now_dec[j];
            }
            std::fclose(f);
          }""")
rep("struct BlockDecode {\n","struct BlockDecode {\n  bool settled = false;  // TEMP\n")
rep("      prev = dec.bits;\n      if (same || it + 1 == iters) break;","      prev = dec.bits;\n      out.settled = same;\n      if (same || it + 1 == iters) break;")
rep('std::fprintf(f, "%s %zu %g %d %.6f %.3f %zu %.6f %.5f %d %d\\n", tag, bi, sc, param, raw, secs, bits.size(), bd.raw_ber, s2, lost, er);',
    'std::fprintf(f, "%s %zu %g %d %.6f %.3f %zu %.6f %.5f %d %d %d %.6f\\n", tag, bi, sc, param, raw, secs, bits.size(), bd.raw_ber, s2, lost, er, int(used && tb.settled), used ? tb.raw_ber : -1.0);')
Path("build/rescue/appc_rx_x.cpp").write_text(s)
