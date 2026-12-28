// 150L first stream block only. No flush or access to later decisions.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <vector>

using namespace m110a;
using IQ = std::vector<complex_t>;
using Bytes = std::vector<uint8_t>;
constexpr int N = 288 * 40;

Bytes read(const std::string& name) {
    std::ifstream f(name, std::ios::binary);
    if (!f) throw std::runtime_error(name);
    return Bytes(std::istreambuf_iterator<char>(f), {});
}

int errors(const Bytes& bits, const Bytes& data) {
    if (bits.size()!=686 || data.size()*8<bits.size()) throw std::runtime_error("extent");
    int count=0;
    for (size_t i=0;i<bits.size();++i) count+=bits[i]!=((data[i/8]>>(i%8))&1);
    return count;
}

Bytes decode(const IQ& x, int sign, float snr) {
    M110ACodec c(ModeId::M150L);
    std::vector<soft_bit_t> soft;
    c.demap_frames(x,0,288,sign,DecodeOptions::snr_weighted(snr),soft);
    auto v=c.block_viterbi_input(soft);
    if (v.size()!=1440) throw std::runtime_error("block size");
    ViterbiDecoder decoder;
    Bytes bits;
    for (size_t k=0;k<v.size();k+=2) {
        int b=decoder.decode_soft(v[k],v[k+1]);
        if (b>=0) bits.push_back(b);
    }
    return bits;
}

void measure(const IQ& x, const Bytes& truth, const std::string& key, bool replay) {
    M110ACodec c(ModeId::M150L);
    int off=c.probe_phase_offset(x);
    DataScramblerFixed scr;
    std::string signs;
    for (int f=0;f<286;++f) {
        double dot=0,power=0,ref=0;
        for (int i=0;i<40;++i) {
            auto s=PSK8_POINTS[scr.next()&7];
            if (i<20) continue;
            const auto v=x[40*f+i];
            dot+=std::real(v*std::conj(s));
            power+=std::norm(v);
            ref+=std::norm(s);
        }
        if (f<5) continue;
        double q=power>0 ? (off==4 ? -dot : dot)/std::sqrt(power*ref) : 0;
        signs+=q<0 ? '1' : '0';
    }
    float snr=replay ? c.estimate_snr_from_probes(x) : 2.f;
    auto a=decode(x,off,snr), b=decode(x,4-off,snr);
    if (replay && errors(a,read(key+"/observe.cat"))) throw std::runtime_error("native drift");
    std::cout<<key<<' '<<off<<' '<<errors(a,truth)<<' '<<errors(b,truth)<<' '<<signs<<'\n';
}

int main(int argc,char** argv) {
    static_assert(sizeof(complex_t)==8);
    if (argc<2) return 2;
    if (std::string(argv[1])!="--controls") {
        for (int i=1;i<argc;++i) {
            std::string dir=argv[i];
            IQ x(N);
            std::ifstream f(dir+"/eq.stream",std::ios::binary);
            if (!f.read(reinterpret_cast<char*>(x.data()),N*sizeof(complex_t)))
                throw std::runtime_error("short capture");
            measure(x,read(dir+"/truth"),dir,true);
        }
        return 0;
    }
    for (int seed:{6660101,6660102}) {
        std::mt19937 rng(seed);
        Bytes data(200);
        for (auto& b:data) b=uint8_t(rng()&255u);
        M110ACodec tx(ModeId::M150L);
        auto positive=tx.encode_with_probes(data);
        if (positive.size()<N) return 2;
        positive.resize(N);
        auto negative=positive;
        for (auto& v:negative) v=-v;
        auto label=std::to_string(seed)+"/";
        measure(positive,data,label+"positive",false);
        measure(negative,data,label+"negative",false);
        auto sustained=positive;
        std::copy_n(negative.begin(),8*40,sustained.begin());
        for (int end:{20,28,36,52,76,100,144,200,264,288}) {
            auto y=negative;
            std::copy(positive.begin()+8*40,positive.begin()+end*40,y.begin()+8*40);
            if (std::mismatch(y.begin(),y.end(),sustained.begin()).first-y.begin()!=end*40)
                throw std::runtime_error("common prefix");
            measure(y,data,label+std::to_string(end),false);
        }
    }
}
