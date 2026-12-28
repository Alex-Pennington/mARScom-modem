// Post-decode local evidence only. No payload, intervention or delivery logic.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>

using namespace m110a;
using V = std::vector<complex_t>;

int main(int argc,char** argv) {
    static_assert(sizeof(complex_t)==8);
    for (int n=1;n<argc;++n) {
        std::ifstream in(argv[n],std::ios::binary|std::ios::ate);
        if (!in || in.tellg()<11520*8) throw std::runtime_error("short capture");
        V x(std::min<long>(34560,long(in.tellg())/8));
        in.seekg(0);
        if (!in.read(reinterpret_cast<char*>(x.data()),x.size()*8))
            throw std::runtime_error("truncated capture");
        M110ACodec reader(ModeId::M150L);
        DataScramblerFixed scr;
        int sign=reader.probe_phase_offset(x)==4 ? -1 : 1;
        for (size_t f=0;f<x.size()/40;++f) {
            double dot=0,power=0,ref=0;
            for (int i=0;i<40;++i) {
                auto s=PSK8_POINTS[scr.next()&7];
                if (i<20) continue;
                auto v=x[f*40+i];
                dot+=std::real(v*std::conj(s));
                power+=std::norm(v);
                ref+=std::norm(s);
            }
            // Last two probes may convey mode information. Never score them.
            if (f%288>=286) continue;
            std::printf("%s %zu %.8f\n",argv[n],f,power>0 ? sign*dot/std::sqrt(power*ref) : 0);
        }
    }
}
