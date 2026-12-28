// 150L first-block evidence only. No finish, acceptance or feedback.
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
constexpr int N = 288*40;

static void trial(const IQ& x, int off, const Bytes& truth) {
    M110ACodec codec(ModeId::M150L);
    std::vector<soft_bit_t> soft;
    codec.demap_frames(x,0,288,off,DecodeOptions::snr_weighted(2.f),soft);
    auto v=codec.block_viterbi_input(soft);
    if (v.size()!=1440 || truth.size()<86) throw std::runtime_error("extent");
    ViterbiDecoder decoder;
    Bytes bits;
    for (size_t i=0;i<v.size();i+=2) {
        int b=decoder.decode_soft(v[i],v[i+1]);
        if (b>=0) bits.push_back(b);
    }
    if (bits.size()!=686) throw std::runtime_error("traceback");
    int errors=0;
    for (size_t i=0;i<bits.size();++i) errors+=bits[i]!=((truth[i/8]>>(i%8))&1);
    auto mismatch=codec.fec_block_mismatches(v,bits,v.size()).at(0);
    auto zeros=std::count(v.begin(),v.begin()+2*bits.size(),0);
    std::cout<<' '<<errors<<' '<<mismatch<<' '<<zeros;
}

static void inspect(IQ x, const Bytes& truth, const std::string& label) {
    M110ACodec codec(ModeId::M150L);
    int off=codec.probe_phase_offset(x), opposed=0;
    DataScramblerFixed scr;
    IQ local=x;
    bool reverse=false;
    for (int f=0;f<288;++f) {
        double dot=0;
        for (int i=0;i<40;++i) {
            auto ref=PSK8_POINTS[scr.next()&7];
            if (i>=20) dot+=std::real(x[40*f+i]*std::conj(ref));
        }
        if (f<286) reverse=dot<0;
        if (f>=5 && f<286 && reverse!=(off==4)) ++opposed;
        if (reverse) for (int j=40*f;j<40*f+40;++j) local[j]=-local[j];
    }
    std::cout<<label<<' '<<off<<' '<<opposed;
    trial(x,off,truth);
    trial(x,4-off,truth);
    trial(local,0,truth);
    std::cout<<'\n';
}

// Secondary diagnostic. Derive the startup support independently of payload.
// Mark repeated positions that do not invert when every input bit is inverted.
static void startup(int seed, bool agreement=false) {
    M110ACodec tx(ModeId::M150L);
    std::mt19937 rng(seed);
    Bytes data(200);
    for (auto& b:data) b=uint8_t(rng()&255u);
    IQ clean=tx.encode_with_probes(data);
    clean.resize(N);
    Bytes complement=data;
    for (auto& b:complement) b^=255;
    M110ACodec tx2(ModeId::M150L);
    auto inverse=tx2.encode_with_probes(complement);
    ConvEncoder code;
    std::vector<int> support;
    for (int t=0;t<720;++t) {
        auto [a,b]=code.encode_bit(1);
        if (!a) support.push_back(2*t);
        if (!b) support.push_back(2*t+1);
    }
    if (support.empty() || support.back()>=12) throw std::runtime_error("support");
    for (int shift:{0,200}) {
        for (size_t n=1;n<=support.size();++n) {
            std::vector<soft_bit_t> mask(5760);
            for (size_t j=0;j<n;++j) {
                int k=support[j]+shift;
                for (int r=0;r<4;++r) mask[8*(k/2)+2*r+k%2]=1;
            }
            MultiModeInterleaver il(tx.config().interleaver);
            mask=il.interleave(mask);
            IQ flip=clean,erase=clean;
            for (int k=0;k<5760;++k) {
                int i=40*(k/20)+k%20;
                if (!shift && n==support.size() &&
                    bool(mask[k])!=(std::abs(clean[i]-inverse[i])<1e-5f))
                    throw std::runtime_error("independent TX support mismatch");
                if (mask[k]) { flip[i]=-flip[i]; erase[i]=0; }
            }
            if (agreement) {
                // Separate seeds. Cross the four-position challenge with
                // a probe-only turn, retaining both single-factor controls.
                if (n==4 && !shift) {
                    for (int a:{0,1}) for (int b:{0,1}) {
                        auto z=a ? flip : clean;
                        if (b) for (int f=8;f<168;++f)
                            for (int i=20;i<40;++i) z[f*40+i]=-z[f*40+i];
                        inspect(z,data,"cross "+std::to_string(seed)+" "+
                                std::to_string(a)+" "+std::to_string(b));
                    }
                }
                continue;
            }
            auto label=std::to_string(seed)+" "+std::to_string(shift)+" "+std::to_string(n);
            inspect(flip,data,"flip "+label);
            inspect(erase,data,"erase "+label);
        }
    }
}

int main(int argc,char** argv) {
    if (argc==2 && std::string(argv[1])=="--startup") {
        for (int seed:{6480201,6480202}) startup(seed);
        return 0;
    }
    if (argc==2 && std::string(argv[1])=="--cross") {
        for (int seed:{6480301,6480302}) startup(seed,true);
        return 0;
    }
    if (argc>1) {
        for (int i=1;i<argc;++i) {
            std::string d=std::string(argv[i])+"/";
            IQ x(N);
            std::ifstream in(d+"eq.stream",std::ios::binary), f(d+"truth",std::ios::binary);
            if (!in.read(reinterpret_cast<char*>(x.data()),N*sizeof(complex_t)))
                throw std::runtime_error("short stream");
            inspect(x,Bytes(std::istreambuf_iterator<char>(f),{}),argv[i]);
        }
        return 0;
    }
    for (int seed : {6480101,6480102}) {
        std::mt19937 rng(seed);
        Bytes data(200);
        for (auto& b:data) b=uint8_t(rng()&255u);
        M110ACodec tx(ModeId::M150L);
        auto clean=tx.encode_with_probes(data);
        if (clean.size()<N) throw std::runtime_error("short TX");
        clean.resize(N);
        auto run=[&](int start,int len,std::string kind) {
            auto x=clean;
            for (int f=start;f<start+len;++f)
                for (int i=0;i<40;++i)
                    if (kind=="both" || (kind=="data" ? i<20 : i>=20))
                        x[40*f+i]=-x[40*f+i];
            inspect(x,data,std::to_string(seed)+" "+kind+" "+std::to_string(start)+" "+std::to_string(len));
        };
        run(0,0,"both");
        run(0,288,"both");
        for (int start:{8,116})
            for (int len:{24,136,140,141,144,148,160}) run(start,len,"both");
        run(8,160,"data");
        run(8,160,"probe");
    }
}
