// Isolated first-block evidence. No flush, EOM information or receiver feedback.
#include "modem/m110a_codec.h"
#include <cstdio>
#include <fstream>
#include <iterator>
#include <stdexcept>
#include <vector>

using namespace m110a;
using Symbols = std::vector<complex_t>;
using Bytes = std::vector<uint8_t>;

static Bytes prefix(const Symbols& x,int off,float snr) {
    M110ACodec c(ModeId::M150L);
    auto opts=DecodeOptions::snr_weighted(snr);
    std::vector<soft_bit_t> soft;
    c.demap_frames(x,0,288,off,opts,soft);
    if (soft.size()!=size_t(c.block_size())) throw std::runtime_error("partial block");
    c.select_zero_interleave(soft);
    auto v=c.block_viterbi_input(soft);
    ViterbiDecoder vit;
    Bytes bits;
    for (size_t i=0;i+1<v.size();i+=2) {
        int b=vit.decode_soft(v[i],v[i+1]);
        if (b>=0) bits.push_back(uint8_t(b));
    }
    return bits;
}

static int errors(const Bytes& bits,const std::string& file) {
    std::ifstream f(file,std::ios::binary);
    Bytes ref(std::istreambuf_iterator<char>(f),{});
    if (bits.size()<640 || ref.size()*8<bits.size()) throw std::runtime_error("extent");
    int n=0;
    for (size_t i=0;i<bits.size();++i) n+=bits[i]!=((ref[i/8]>>(i%8))&1);
    return n;
}

// First four votes were frozen. The final four are exploratory.
static std::string windows(const Symbols& x) {
    M110ACodec c(ModeId::M150L);
    std::string votes;
    for (int start:{0,8,16,24,64,128,192,256}) {
        auto first=x.begin()+start*40;
        votes+=std::to_string(c.probe_phase_offset(Symbols(first,first+200)));
    }
    return votes;
}

// Secondary codec-only stress. Keep complete frame data and probes together.
static void transient(const Symbols& x,const std::string& d) {
    M110ACodec c(ModeId::M150L);
    // Same five-frame votes for a temporary sign excursion and a lasting turn.
    // Always negate complete frames, including both data and probes.
    for (int end:{29,288}) {
        auto y=x;
        for (int k=8*40;k<end*40;++k) y[k]=-y[k];
        for (auto& z:y) z=-z; // initial sustained negative control
        auto votes=windows(y);
        float snr=c.estimate_snr_from_probes(y);
        auto a=prefix(y,4,snr),b=prefix(y,0,snr);
        std::printf("%s %d %s %zu %d %d\n",d.c_str(),end,votes.c_str(),a.size(),
                    errors(a,d+"truth"),errors(b,d+"truth"));
    }
}

int main(int argc,char** argv) {
    for (int i=1;i<argc;++i) {
        std::string d=std::string(argv[i])+"/";
        Symbols x(288*40);
        std::ifstream in(d+"eq.stream",std::ios::binary);
        if (!in.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(complex_t)))
            throw std::runtime_error("short input");
        M110ACodec c(ModeId::M150L);
        if (d.size()>=7 && d.substr(d.size()-7)=="normal/") transient(x,d);
        int off=c.probe_phase_offset(x);
        float snr=c.estimate_snr_from_probes(x);
        auto a=prefix(x,off,snr),b=prefix(x,4-off,snr);
        if (errors(a,d+"observe.cat")) throw std::runtime_error("stream prefix mismatch");
        auto votes=windows(x);
        for (auto& z:x) z=-z;
        if (prefix(x,4-off,snr)!=a || prefix(x,off,snr)!=b)
            throw std::runtime_error("fixed-weight polarity pair");
        float neg=c.estimate_snr_from_probes(x);
        auto u=prefix(x,4-off,neg),v=prefix(x,off,neg);
        std::printf("%s %zu %d %d %.4f %.4f %d %d %s %s %d %d\n",argv[i],a.size(),
                    errors(a,d+"truth"),errors(b,d+"truth"),snr,neg,
                    errors(u,d+"truth"),errors(v,d+"truth"),votes.c_str(),windows(x).c_str(),int(a!=u),int(b!=v));
    }
}
