// Offline full-codec replay only. Never feed a shadow result into the receiver.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
using namespace m110a;
using IQ = std::vector<complex_t>;
using Bytes = std::vector<uint8_t>;

static std::vector<int> unpack(const Bytes& x) {
    std::vector<int> bits;
    for (auto b:x) for (int k=0;k<8;++k) bits.push_back((b>>k)&1);
    return bits;
}

static Bytes replay(const IQ& x, int off, DecodeOptions opts) {
    M110ACodec c(ModeId::M150L);
    std::vector<soft_bit_t> soft,input;
    c.demap_frames(x,0,x.size()/40,off,opts,soft);
    size_t block=c.block_size();
    while (soft.size()%block) soft.push_back(0);
    for (size_t i=0;i<soft.size();i+=block) {
        auto v=c.block_viterbi_input({soft.begin()+i,soft.begin()+i+block});
        input.insert(input.end(),v.begin(),v.end());
    }
    ViterbiDecoder decoder;
    Bytes bits;
    decoder.decode_block(input,bits,true);
    return c.bits_to_bytes(bits);
}

static void inspect(const IQ& x, const Bytes& truth, const std::string& label) {
    const auto marker=unpack({0xd2,0xa6,0xa5,0x4d});
    auto ref=unpack(truth);
    M110ACodec c(ModeId::M150L);
    int off=c.probe_phase_offset(x);
    auto opts=DecodeOptions::snr_weighted(c.estimate_snr_from_probes(x));
    auto stock=c.decode_with_probes(x,opts,nullptr,true);
    std::cout<<label<<' '<<off;
    for (int k:{off,4-off}) {
        auto bytes=replay(x,k,opts);
        if (k==off && bytes!=stock) throw std::runtime_error("native parity");
        auto bits=unpack(bytes);
        auto pos=std::search(bits.begin(),bits.end(),marker.begin(),marker.end());
        int at=pos==bits.end() ? -1 : int(pos-bits.begin());
        int tail=-1;
        if (at>=0 && bits.end()-pos>=176) tail=std::count(pos+32,pos+176,1);
        int errors=0, prefix=0;
        for (size_t j=0;j<std::min(bits.size(),ref.size());++j) {
            errors+=bits[j]!=ref[j];
            if (int(j)<at) prefix+=bits[j]!=ref[j];
        }
        std::cout<<' '<<bytes.size()<<' '<<at<<' '<<tail<<' '<<errors<<' '<<(at<0?-1:prefix);
    }
    std::cout<<'\n';
}

int main(int argc,char** argv) {
    for (int n=1;n<argc;++n) {
        std::string d=std::string(argv[n])+"/";
        std::ifstream f(d+"truth",std::ios::binary), g(d+"eq.file",std::ios::binary|std::ios::ate);
        long size=g.tellg();
        if (!f || size<11520*8 || size%sizeof(complex_t)) throw std::runtime_error("extent");
        IQ x(size/sizeof(complex_t));
        g.seekg(0);
        if (!g.read(reinterpret_cast<char*>(x.data()),size)) throw std::runtime_error("short read");
        inspect(x,Bytes(std::istreambuf_iterator<char>(f),{}),argv[n]);
    }
    if (argc>1) return 0;
    // Additional seeds put the inverse marker in the final occupied block.
    for (int seed:{6490101,6490102,6490201,6490202}) {
        const int at=seed<6490200 ? 40 : 178;
        std::mt19937 rng(seed);
        Bytes base(200);
        for (auto& b:base) b=uint8_t(rng()&255u);
        for (int ending:{0,1}) for (int decoy:{0,1,2}) {
            Bytes data=base;
            if (decoy) {
                Bytes inverse={0x2d,0x59,0x5a,0xb2};
                std::copy(inverse.begin(),inverse.end(),data.begin()+at);
                if (decoy==2) std::fill_n(data.begin()+at+4,18,255);
            }
            M110ACodec tx(ModeId::M150L);
            auto x=tx.encode_bits_with_probes(unpack(data),ending);
            inspect(x,data,std::to_string(seed)+" "+std::to_string(ending)+" "+std::to_string(decoy));
        }
    }
}
