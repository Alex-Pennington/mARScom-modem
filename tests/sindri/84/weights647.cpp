// Isolate offset and SNR effects on the first 150L block before any flush.
#include "modem/m110a_codec.h"
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
using namespace m110a;
using IQ = std::vector<complex_t>;
using Bits = std::vector<int>;

static Bits read_bits(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    Bits bits;
    char byte;
    while (f.get(byte))
        for (int k=0; k<8; ++k) bits.push_back((static_cast<unsigned char>(byte)>>k)&1);
    if (bits.size()<686) throw std::runtime_error("short reference");
    return bits;
}

static Bits trial(const IQ& x, int offset, float snr) {
    M110ACodec c(ModeId::M150L);
    std::vector<soft_bit_t> soft;
    c.demap_frames(x,0,288,offset,DecodeOptions::snr_weighted(snr),soft);
    if (soft.size()!=size_t(c.block_size())) throw std::runtime_error("partial block");
    auto v=c.block_viterbi_input(soft);
    ViterbiDecoder decoder;
    Bits bits;
    for (size_t i=0; i+1<v.size(); i+=2) {
        int b=decoder.decode_soft(v[i],v[i+1]);
        if (b>=0) bits.push_back(b);
    }
    if (bits.size()!=686) throw std::runtime_error("prefix length");
    return bits;
}

static int distance_to(const Bits& x, const Bits& y) {
    int n=0;
    for (size_t i=0; i<x.size(); ++i) n+=x[i]!=y.at(i);
    return n;
}

int main(int argc,char** argv) {
    if (argc!=2 && argc!=3) return 2;
    const std::string dir=std::string(argv[1])+"/";
    IQ x(288*40);
    std::ifstream f(dir+"eq.stream", std::ios::binary);
    if (!f.read(reinterpret_cast<char*>(x.data()),sizeof(complex_t)*x.size()))
        throw std::runtime_error("short capture");
    // Optional exploratory codec-only control. Never changes the native captures.
    if (argc==3) {
        int start=std::stoi(argv[2]);
        if (start!=32 && start!=64) return 2;
        for (int i=start;i<286;i+=64)
            for (int j=i*40;j<(i+5)*40;++j) x[j]=-x[j];
    }
    M110ACodec c(ModeId::M150L);
    const auto off=c.probe_phase_offset(x);
    for (int i : {0,8,16,24,64,128,192,256}) {
        IQ w(x.begin()+40*i,x.begin()+40*i+200);
        int a=c.probe_phase_offset(w);
        for (auto& z:w) z=-z;
        std::cout << (a==c.probe_phase_offset(w) ? '?' : char('0'+a));
    }
    auto y=x;
    for (auto& z:y) z=-z;
    float native=c.estimate_snr_from_probes(x), other=c.estimate_snr_from_probes(y);
    std::cout << ' ' << off << ' ' << native << ' ' << other;
    auto truth=read_bits(dir+"truth");
    for (int sign : {off,4-off}) {
        auto a=trial(x,sign,native), b=trial(x,sign,2.f), d=trial(x,sign,other);
        if (argc==2 && sign==off && distance_to(a,read_bits(dir+"observe.cat")))
            throw std::runtime_error("native prefix mismatch");
        for (int n : {distance_to(a,truth),distance_to(b,truth),distance_to(d,truth),
                      distance_to(a,b),distance_to(a,d)}) std::cout << ' ' << n;
    }
    std::cout << '\n';
}
