// Temporary probe: excise() at the base against excise() with the repair, batch and streamed, on
// inputs with no silent stretch. old_excise.h is the base header in namespace m110a::m75old.
#include "api/modem.h"
#include "m110a/m75_excise.h"
#include "old_excise.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using namespace m110a::api;
namespace nw = m110a::m75;
namespace od = m110a::m75old;

struct Diff {
    long calls = 0, ret = 0, stats = 0, out = 0, fl = 0, hit = 0, first_fl = -1, last_hits_old = 0, last_hits_new = 0;
    long frames = 0;
    bool any() const { return ret || stats || out || fl || hit; }
};

static void compare(const Samples& s, size_t chunk, Diff& d) {
    od::ExciseState os; nw::ExciseState ns;
    od::ExciseStats ox; nw::ExciseStats nx;
    std::vector<float> oo, no, rf;
    size_t at = 0;
    bool eof = false;
    while (!eof) {
        const size_t end = chunk ? std::min(s.size(), at + chunk) : s.size();
        rf.insert(rf.end(), s.begin() + at, s.begin() + end);
        at = end;
        eof = at == s.size();
        const bool a = od::excise(rf, 48000, 1800, oo, &ox, od::ExciseTuning(), &os, eof);
        const bool b = nw::excise(rf, 48000, 1800, no, &nx, nw::ExciseTuning(), &ns, eof);
        d.calls++;
        d.ret += a != b;
        d.stats += ox.frames != nx.frames || ox.hit_frames != nx.hit_frames || ox.cut_share != nx.cut_share;
        d.out += oo.size() != no.size() ||
                 (!oo.empty() && std::memcmp(oo.data(), no.data(), oo.size() * sizeof(float)) != 0) ||
                 os.ready != ns.ready;
    }
    d.frames = static_cast<long>(os.fl.size());
    for (size_t f = 0; f < os.fl.size(); f++) {
        if (std::memcmp(&os.fl[f], &ns.fl[f], sizeof(double)) != 0) {
            if (d.first_fl < 0) d.first_fl = static_cast<long>(f);
            d.fl++;
        }
        d.hit += os.hit[f] != ns.hit[f];
    }
    d.last_hits_old = os.nhit;
    d.last_hits_new = ns.nhit;
}

int main() {
    TxConfig t; t.mode = Mode::M75_SHORT; t.sample_rate = 48000; t.include_leading_symbols = false;
    const std::string text = "THE QUICK BROWN FOX";
    ModemTX tx(t);
    const Samples burst = tx.encode(std::vector<uint8_t>(text.begin(), text.end())).value();
    const char* names[] = {"noise", "burst", "tone", "sweep", "fsk"};
    const long rem[] = {0, 1, 2, 511, 1023};
    long total = 0, bad_without = 0, bad_with = 0, decisions = 0;
    for (int kind = 0; kind < 5; kind++)
        for (int seed = 1; seed <= 6; seed++)
            for (long r : rem) {
                std::mt19937 rng(seed * 100 + kind);
                std::normal_distribution<float> n(0.0f, seed % 3 == 0 ? 0.001f : (seed % 3 == 1 ? 0.02f : 0.1f));
                const size_t lead = 24000 + 700 * seed;
                size_t len = lead + burst.size() + 48000;
                len = len / 1024 * 1024 + r;
                Samples s(len);
                for (auto& v : s) v = n(rng);
                if (kind)
                    for (size_t i = 0; i < burst.size(); i++) s[lead + i] += burst[i];
                double ph = 0;
                for (size_t i = 0; i < len; i++) {
                    const double sec = i / 48000.0;
                    if (kind == 2) s[i] += 0.5f * static_cast<float>(std::sin(2 * M_PI * (900 + 250 * seed) * sec));
                    if (kind == 3) s[i] += 0.5f * static_cast<float>(std::sin(2 * M_PI * (900 + 150 * std::fmod(sec, 10.0)) * sec));
                    if (kind == 4) {
                        ph += 2 * M_PI * (((i / 640) * 2654435761u >> 7 & 1) ? 1700.0 + 50 * seed : 1300.0) / 48000.0;
                        s[i] += 0.5f * static_cast<float>(std::sin(ph));
                    }
                }
                for (size_t chunk : {size_t(0), size_t(997), size_t(48000)}) {
                    Diff d;
                    compare(s, chunk, d);
                    total++;
                    const bool with = r == 0 || r == 1;
                    if (d.any()) (with ? bad_with : bad_without)++;
                    if (d.hit || d.ret) decisions++;
                    if (d.any() || (chunk == 0 && r == 0))
                        printf("%s seed %d rem %ld chunk %zu: calls %ld, differ ret %ld stats %ld out %ld; frames %ld, "
                               "floors differ %ld (first %ld), hit decisions differ %ld; hits old %ld new %ld\n",
                               names[kind], seed, r, chunk, d.calls, d.ret, d.stats, d.out, d.frames, d.fl, d.first_fl,
                               d.hit, d.last_hits_old, d.last_hits_new);
                }
            }
    printf("runs %ld; runs that differ: without silent frame %ld, with the silent last padding frame %ld; "
           "runs with a changed decision %ld\n", total, bad_without, bad_with, decisions);
}
