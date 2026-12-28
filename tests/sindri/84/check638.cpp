// Post-capture only. Replay the study Viterbi or recompute the single-path
// 2400S live signal extent independently of receiver finish and host events.
#include "modem/viterbi.h"
#include "modem/scrambler_fixed.h"
#include <iostream>
#include <iterator>
#include <string>

int main(int argc, char **argv) {
    using namespace m110a;
    if (argc != 2) return 2;
    const std::string op(argv[1]);
    if (op == "decode" || op == "full") {
        std::vector<soft_bit_t> x((std::istreambuf_iterator<char>(std::cin)), {});
        if (x.empty() || x.size() % 2) return 3;
        ViterbiDecoder::Config cfg;
        if (op == "full") cfg.traceback_length = int(x.size()/2 + 1);
        ViterbiDecoder vit(cfg);
        std::vector<uint8_t> bits;
        vit.decode_block(x, bits, true);
        if (bits.size() * 2 != x.size()) return 4;
        std::cout.write(reinterpret_cast<const char*>(bits.data()), bits.size());
        return !std::cout;
    }
    if (op != "extent") return 5;
    // api/modem_rx.cpp frame_coherence and signal_frames_rho.
    DataScramblerFixed scrambler;
    std::vector<float> rho;
    complex_t frame[48];
    int last = -1;
    while (std::cin.read(reinterpret_cast<char*>(frame),sizeof frame)) {
        int f = int(rho.size());
        for (int j = 0; j < 32; ++j) scrambler.next();
        double power = 0;
        complex_t sum{};
        for (int j = 32; j < 48; ++j) {
            float angle = scrambler.next() * PI / 4.0f;
            sum += frame[j] * complex_t(std::cos(angle),-std::sin(angle));
            power += std::norm(frame[j]);
        }
        float r = power > 0 ? float(std::norm(sum)/(16*power)) : 0;
        rho.push_back(f % 30 >= 28 ? -1.0f : r);
        if (rho.back() < 0.5f) continue;
        double s = 0;
        int count = 0;
        for (int i = f; i >= 0 && count < 8; --i)
            if (rho[i] >= 0) { s += rho[i]; ++count; }
        if (s >= 0.25*count) last = f;
    }
    int sig = last+1;
    if (sig) while (sig < int(rho.size()) && rho[sig] < 0) ++sig;
    std::cout << rho.size() << ' ' << last << ' ' << sig << ' ' << (sig+4)/30 << '\n';
}
