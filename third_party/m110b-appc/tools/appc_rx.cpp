// appc_rx: decode MIL-STD-188-110B Appendix C bursts from a mono WAV file.
// Prints one JSON line per burst and a final summary line on stdout; writes each burst's payload
// bytes to a file when --out-dir is given.
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>

#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#endif

#include "appc_rx.h"
#include "wav.h"

using namespace appc;

static void usage() {
  std::fprintf(stderr,
               "usage: appc_rx [options] input.wav\n"
               "  --stream-48k      decode raw signed 16-bit little-endian PCM from stdin\n"
               "  --out-dir DIR     write payload bytes per burst to DIR/<name>_bNNN_<mode>.bin\n"
               "  --msb-first       pack payload bits MSB first (default LSB first)\n"
               "  --mode RATE[INT]  force mode, e.g. 3200L or 9600VS (ignore header D symbols)\n"
               "  --variant N|auto  open-point variant 0..11 (default 0 = the standard as read); auto tries all\n"
               "  --threshold X     acquisition threshold (default 0.30)\n"
               "  --floor X         below the threshold, down to X, take a detection whose probes are there\n"
               "  --presence X      probe match those need (see docs/RESULTS.md)\n"
               "  --lambda X        RLS forgetting factor (default 0.99)\n"
               "  --recentre N      second pass moves its timing reference to the channel centroid once it is N or more samples off (default 3, 0 = first pass's)\n"
               "  --turbo-reest N   channel re-estimations from the turbo loop's decisions (default 2)\n"
               "  --turbo-param / --no-turbo-param  parametric two-path channel (2 gains + 2 delays) for the turbo equaliser (default on)\n"
               "  --turbo-param-seg N  symbols per channel segment with --turbo-param (default 8)\n"
               "  --no-carrier-track  keep the carrier from the sync preamble (default: a loop on the mini-probes corrects offset and sweep)\n"
               "  --carrier-g1 X, --carrier-g2 X, --carrier-min-coh X, --carrier-preroll N  carrier loop frequency and sweep gains per frame, minimum tap coherence, frames after which the burst starts again with the loop's carrier (0 = never)\n"
               "  --turbo-rescue-scale X  extrinsic scale of the one rerun of a block whose loop does not settle (default 0.2, 0 = off)\n"
               "  --turbo-block-chan  experimental: re-estimate the channel as one spline over each run of frames\n"
               "  --turbo-min-raw X turbo only blocks whose hard-path raw BER is at least X (default 0.006, negative: every block)\n"
               "  --turbo N         turbo equalisation rounds on blocks the hard path decodes badly (default 16, 0 = off)\n"
               "  --all             also print bursts that are not clean (default prints all; kept for symmetry)\n");
}

static bool parse_mode(const std::string& s, Mode& m) {
  size_t i = 0;
  while (i < s.size() && isdigit((unsigned char)s[i])) ++i;
  Rate r;
  if (!parse_rate(s.substr(0, i), r)) return false;
  m.rate = r;
  std::string rest = s.substr(i);
  if (rest.empty()) rest = (r == Rate::R12800) ? "US" : "L";
  Intlv iv;
  if (!parse_intlv(rest, iv)) return false;
  m.intlv = iv;
  return mode_valid(m);
}

int main(int argc, char** argv) {
  RxConfig cfg;
  std::string in, out_dir;
  bool stream = false;
  for (int i = 1; i < argc; ++i) {
    std::string a = argv[i];
    auto need = [&](const char* what) -> std::string {
      if (i + 1 >= argc) {
        std::fprintf(stderr, "missing value for %s\n", what);
        std::exit(2);
      }
      return argv[++i];
    };
    if (a == "--out-dir") out_dir = need("--out-dir");
    else if (a == "--stream-48k") stream = true;
    else if (a == "--msb-first") cfg.msb_first = true;
    else if (a == "--mode") {
      if (!parse_mode(need("--mode"), cfg.mode)) {
        std::fprintf(stderr, "bad --mode\n");
        return 2;
      }
      cfg.force_mode = true;
    } else if (a == "--variant") {
      std::string v = need("--variant");
      cfg.variant = (v == "auto") ? -1 : std::atoi(v.c_str());
    }
    else if (a == "--threshold") cfg.detect_threshold = std::atof(need("--threshold").c_str());
    else if (a == "--floor") cfg.detect_floor = std::atof(need("--floor").c_str());
    else if (a == "--presence") cfg.probe_presence_min = std::atof(need("--presence").c_str());
    else if (a == "--turbo") cfg.turbo_iters = std::atoi(need("--turbo").c_str());
    else if (a == "--recentre") cfg.recentre = std::atoi(need("--recentre").c_str());
    else if (a == "--turbo-reest") cfg.turbo_reest = std::atoi(need("--turbo-reest").c_str());
    else if (a == "--turbo-block-chan") cfg.turbo_block_chan = true;
    else if (a == "--turbo-param") cfg.turbo_param = true;
    else if (a == "--no-turbo-param") cfg.turbo_param = false;
    else if (a == "--turbo-param-seg") cfg.turbo_param_seg = std::atoi(need("--turbo-param-seg").c_str());
    else if (a == "--no-carrier-track") cfg.carrier_track = false;
    else if (a == "--carrier-g1") cfg.carrier_g1 = std::atof(need("--carrier-g1").c_str());
    else if (a == "--carrier-g2") cfg.carrier_g2 = std::atof(need("--carrier-g2").c_str());
    else if (a == "--carrier-preroll") cfg.carrier_preroll = std::atoi(need("--carrier-preroll").c_str());
    else if (a == "--carrier-min-coh") cfg.carrier_min_coh = std::atof(need("--carrier-min-coh").c_str());
    else if (a == "--turbo-param-retry") cfg.turbo_param_retry = std::atof(need("--turbo-param-retry").c_str());
    else if (a == "--turbo-param-nvar") cfg.turbo_param_nvar_max = std::atof(need("--turbo-param-nvar").c_str());
    else if (a == "--turbo-min-raw") cfg.turbo_min_raw_ber = std::atof(need("--turbo-min-raw").c_str());
    else if (a == "--turbo-scale") cfg.turbo_ext_scale = std::atof(need("--turbo-scale").c_str());
    else if (a == "--turbo-rescue-scale") cfg.turbo_rescue_scale = std::atof(need("--turbo-rescue-scale").c_str());
    else if (a == "--lambda") cfg.lambda = std::atof(need("--lambda").c_str());
    else if (a == "--all") {
    } else if (a == "-h" || a == "--help") {
      usage();
      return 0;
    } else if (!a.empty() && a[0] == '-') {
      std::fprintf(stderr, "unknown option %s\n", a.c_str());
      usage();
      return 2;
    } else in = a;
  }
  if (stream == !in.empty()) {
    usage();
    return 2;
  }
  std::string base = stream ? "stream" : in;
  size_t sl = base.find_last_of('/');
  if (sl != std::string::npos) base = base.substr(sl + 1);
  size_t dot = base.find_last_of('.');
  if (dot != std::string::npos) base = base.substr(0, dot);
  int clean = 0;
  auto report = [&](const Burst& b, size_t i) {
    std::string path;
    // Every decoded burst's payload is written, in stream mode as in file mode. Burst::clean is a
    // quality flag, not a delivery gate: it rides in the JSON line (clean, block_snr_db) beside the
    // payload. MIL-STD-188-110D A.5.1.2.8.2.2: "The data is sent directly to the DTE as it is
    // decoded from the waveform".
    if (!out_dir.empty()) {
      char nm[64];
      std::snprintf(nm, sizeof nm, "_b%03zu_", i);
      path = out_dir + "/" + base + nm + mode_name(b.mode) + ".bin";
      std::ofstream f(path, std::ios::binary);
      f.write(reinterpret_cast<const char*>(b.bytes.data()), std::streamsize(b.bytes.size()));
      if (!f) path = "";
    }
    if (b.clean) ++clean;
    std::printf("%s\n", burst_json(b, int(i), path).c_str());
    if (stream) std::fflush(stdout);
  };
  if (stream) {
#if defined(_WIN32)
    _setmode(_fileno(stdin), _O_BINARY);
#endif
    decode_stream_48k([](std::vector<float>& pcm) {
      std::array<unsigned char, 4800 * 2> raw{};
      const size_t n = std::fread(raw.data(), 1, raw.size(), stdin);
      pcm.resize(n / 2);
      for (size_t i = 0; i < pcm.size(); ++i) {
        const int u = raw[2 * i] | (raw[2 * i + 1] << 8);
        pcm[i] = float(u < 32768 ? u : u - 65536) / 32768;
      }
      return n == raw.size();
    }, cfg, report);
    return std::ferror(stdin) ? 1 : 0;
  }
  Wav w;
  std::string err;
  if (!read_wav(in, w, &err)) {
    std::printf("{\"type\":\"error\",\"file\":\"%s\",\"error\":\"%s\"}\n", in.c_str(), err.c_str());
    return 2;
  }
  const auto bursts = decode_audio(w.samples, w.rate, cfg);
  for (size_t i = 0; i < bursts.size(); ++i) report(bursts[i], i);
  std::printf("{\"type\":\"summary\",\"file\":\"%s\",\"sample_rate\":%.0f,\"duration_s\":%.3f,\"bursts\":%zu,\"clean\":%d}\n",
              in.c_str(), w.rate, w.samples.size() / w.rate, bursts.size(), clean);
  return 0;
}
