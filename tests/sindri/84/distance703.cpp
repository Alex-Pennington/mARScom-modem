// First 150L block only. Map the two paths and compare their Viterbi input metrics.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
using namespace m110a;
using Bytes = std::vector<uint8_t>;
using IQ = std::vector<complex_t>;
using Soft = std::vector<soft_bit_t>;

static void require(bool ok) { if (!ok) throw std::runtime_error("703 invariant"); }

static Bytes code(const Bytes& payload) {
    ConvEncoder encoder;
    Bytes v;
    require(payload.size()>=90);
    for (int i=0;i<720;++i) {
        auto [a,b]=encoder.encode_bit((payload[i/8]>>(i%8))&1);
        v.push_back(a);
        v.push_back(b);
    }
    return v;
}

static Bytes read(const std::string& name) {
    std::ifstream in(name,std::ios::binary);
    require(bool(in));
    return Bytes(std::istreambuf_iterator<char>(in),{});
}

static std::vector<int> positions(int target) {
    Bytes delta(90,0);
    delta[target/8]=1<<(target%8);
    auto v=code(delta);
    std::vector<int> ids;
    for (int k=0;k<1440;++k) if (v[k]) ids.push_back(k);
    require(ids.size()==10);
    return ids;
}

static void mapping(int target) {
    M110ACodec c(ModeId::M150L);
    MultiModeInterleaver il(c.config().interleaver);
    Soft tags(5760);
    int n=0;
    for (int k:positions(target)) for (int j=0;j<4;++j) tags[8*(k/2)+2*j+k%2]=++n;
    auto out=il.interleave(tags);
    std::vector<int> indices(40,-1);
    for (int i=0;i<5760;++i) if (out[i]) indices.at(out[i]-1)=40*(i/20)+i%20;
    std::cout<<target;
    for (int i:indices) { require(i>=0); std::cout<<' '<<i; }
    std::cout<<'\n';
}

static void compare(const std::string& d,int target) {
    auto truth=read(d+"/truth");
    auto v=code(truth);
    truth[target/8]^=1<<(target%8);
    auto other=code(truth);
    IQ x(11520);
    std::ifstream in(d+"/eq.stream",std::ios::binary);
    require(bool(in.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(complex_t))));
    M110ACodec c(ModeId::M150L);
    require(c.probe_phase_offset(x)==0);
    Soft raw;
    c.demap_frames(x,0,288,0,DecodeOptions::snr_weighted(c.estimate_snr_from_probes(x)),raw);
    auto metric=c.block_viterbi_input(raw);
    require(metric.size()==v.size());
    MultiModeInterleaver il(c.config().interleaver);
    auto w=il.deinterleave(raw);
    auto bytes=read(d+"/plain.stream.bin");
    require(bytes.size()>=90);
    ViterbiDecoder decoder;
    int j=0;
    for (int k=0;k<1440;k+=2) {
        int b=decoder.decode_soft(metric[k],metric[k+1]);
        if (b<0) continue;
        require(b==((bytes[j/8]>>(j%8))&1));
        ++j;
    }
    require(j==686);
    int sum=0,unclipped=0;
    std::cout<<target;
    for (int k=0;k<1440;++k) if (v[k]!=other[k]) {
        int r=0;
        for (int i=0;i<4;++i) r+=w[8*(k/2)+2*i+k%2];
        require(std::clamp(r,-127,127)==metric[k]);
        int sign=v[k] ? -1 : 1;
        sum+=sign*metric[k];
        unclipped+=sign*r;
        std::cout<<' '<<sign*metric[k];
    }
    std::cout<<' '<<sum<<' '<<unclipped<<'\n';
}

int main(int argc,char** argv) {
    for (int t:{2,102}) {
        if (argc==1) mapping(t);
        else if (argc==2) compare(argv[1],t);
        else return 2;
    }
}
