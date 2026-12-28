// Post-hoc diagnostic only. Never feeds a sign back to the receiver.
#include "modem/m110a_codec.h"
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>

int main(int argc,char** argv) {
    using namespace m110a;
    M110ACodec reader(ModeId::M150L);
    for (int i=1;i<argc;++i) {
        std::ifstream in(argv[i],std::ios::binary);
        std::vector<complex_t> eq(36*40);
        if (!in.read(reinterpret_cast<char*>(eq.data()),eq.size()*sizeof(complex_t)))
            throw std::runtime_error("short trace");
        std::printf("%s",argv[i]);
        // Eight frames are two full scrambler cycles. Each vote uses five.
        for (int start:{0,8,16,24}) {
            auto first=eq.begin()+40*start;
            std::vector<complex_t> w(first,first+200);
            int normal=reader.probe_phase_offset(w);
            for (auto& x:w) x=-x;
            int opposite=reader.probe_phase_offset(w);
            std::printf(" %d/%d",normal,opposite);
        }
        std::puts("");
    }
}
