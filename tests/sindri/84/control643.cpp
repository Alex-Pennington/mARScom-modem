// Isolate the public phase reader using ideal probes. No modem decisions.
#include "modem/m110a_codec.h"
#include <cstdio>
#include <stdexcept>
#include <vector>

int main() {
    using namespace m110a;
    M110ACodec codec(ModeId::M150L);
    for (int early : {0,4}) {
        for (int late : {0,4}) {
            DataScramblerFixed scr;
            std::vector<std::complex<float>> samples;
            for (int f=0; f<288; ++f) {
                for (int i=0; i<40; ++i) {
                    const int data = i<20 && (i+f)%3 ? 4 : 0;
                    samples.push_back(PSK8_POINTS[(scr.next()+data+(f<5 ? early : late)) & 7]);
                }
            }
            const int actual = codec.probe_phase_offset(samples);
            if (actual != early) throw std::runtime_error("probe vote changed");
            std::printf("early=%d late=%d selected=%d\n",early,late,actual);
        }
    }
}
