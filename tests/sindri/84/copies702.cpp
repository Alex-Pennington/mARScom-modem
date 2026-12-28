// 150L retained first-block diagnostic. Label after decoding both signs.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>

using namespace m110a;
using IQ = std::vector<complex_t>;
using Bits = std::vector<uint8_t>;
using Soft = std::vector<soft_bit_t>;
constexpr int N=288*40;
static void check(bool ok) { if (!ok) throw std::runtime_error("702 invariant"); }

static Bits encode(const Bits& b) {
    ConvEncoder c;
    Bits v;
    for (int i:b) {
        auto [a,z]=c.encode_bit(i);
        v.push_back(a);
        v.push_back(z);
    }
    return v;
}

static int index_of(int k,int r) { return 8*(k/2)+2*r+k%2; }

static std::vector<int> support() {
    auto v=encode(Bits(720,1));
    std::vector<int> ids;
    for (int k=0;k<1440;++k) if (!v[k]) ids.push_back(k);
    check(ids.size()==6 && ids.back()<12);
    return ids;
}

static std::vector<int> mapping(int shift=0) {
    Soft m(5760);
    int n=0;
    for (int k:support()) for (int r=0;r<4;++r) m[index_of(k+shift,r)]=++n;
    M110ACodec c(ModeId::M150L);
    MultiModeInterleaver il(c.config().interleaver);
    auto a=il.interleave(m);
    std::vector<int> p(n,-1);
    for (int i=0;i<5760;++i) if (a[i]) p.at(a[i]-1)=40*(i/20)+i%20;
    for (int i:p) check(i>=0);
    return p;
}

struct Trial { Bits bits,code; Soft copies; };
static Trial decode(const IQ& x,int off,float snr) {
    M110ACodec c(ModeId::M150L);
    Soft s;
    c.demap_frames(x,0,288,off,DecodeOptions::snr_weighted(snr),s);
    check(s.size()==5760);
    MultiModeInterleaver il(c.config().interleaver);
    auto copies=il.deinterleave(s);
    auto v=c.block_viterbi_input(s);
    check(v.size()==1440);
    for (int k=0;k<1440;++k) {
        int total=0;
        for (int r=0;r<4;++r) total+=copies.at(index_of(k,r));
        check(std::clamp(total,-127,127)==v[k]);
    }
    ViterbiDecoder dec;
    Bits bits;
    for (int i=0;i<1440;i+=2) {
        int b=dec.decode_soft(v[i],v[i+1]);
        if (b>=0) bits.push_back(b);
    }
    check(bits.size()==686);
    return {bits,encode(bits),copies};
}

static int errors(const Bits& b,const Bits& data) {
    check(data.size()*8>=b.size());
    int n=0;
    for (size_t i=0;i<b.size();++i) n+=b[i]!=((data[i/8]>>(i%8))&1);
    return n;
}

static Bits read_bytes(std::string p) {
    std::ifstream f(p,std::ios::binary);
    check(bool(f));
    return Bits(std::istreambuf_iterator<char>(f),{});
}

static void inspect(const IQ& x,const Bits& truth,const std::string& id,bool saved) {
    M110ACodec c(ModeId::M150L);
    int off=c.probe_phase_offset(x);
    check(off==0 || off==4);
    float snr=saved ? c.estimate_snr_from_probes(x) : 2.f;
    auto a=decode(x,off,snr),b=decode(x,4-off,snr);
    if (saved) check(!errors(a.bits,read_bytes(id+"/observe.cat")));
    std::cout<<id<<' '<<off<<' '<<errors(a.bits,truth)<<' '<<errors(b.bits,truth);
    auto val=[](const Trial& t,int k,int r) {
        return (t.code[k] ? -1 : 1)*int(t.copies[index_of(k,r)]);
    };
    int diff=0,margin=0,hard=0;
    for (int k=0;k<1372;++k) {
        diff+=a.code[k]==b.code[k];
        for (int r=0;r<4;++r) {
            int u=val(a,k,r),v=val(b,k,r);
            margin+=u-v;
            hard+=(u>0)-(u<0)-(v>0)+(v<0);
        }
    }
    std::cout<<' '<<diff<<' '<<margin<<' '<<hard;
    for (int k:support()) for (int r=0;r<4;++r) std::cout<<' '<<val(a,k,r);
    std::cout<<' ';
    for (int k=0;k<1372;++k) if (a.code[k]==b.code[k]) std::cout<<k<<',';
    std::cout<<'\n';
}

static void controls() {
    auto p=mapping();
    for (int seed:{6480201,6480202,6480301,6480302,7020101,7020102}) {
        std::mt19937 gen(seed);
        Bits truth(200);
        for (auto& b:truth) b=gen()&255;
        M110ACodec tx(ModeId::M150L);
        auto clean=tx.encode_with_probes(truth);
        clean.resize(N);
        for (int n=0;n<=4;++n) {
            IQ x=clean;
            if (seed<6480300) {
                if (n) continue;
                for (int j:p) x[j]=0;
            } else if (seed<7020000) {
                if (n!=4) continue;
                for (int j=0;j<16;++j) x[p[j]]=-x[p[j]];
                for (int f=8;f<168;++f) for (int i=20;i<40;++i) x[40*f+i]=-x[40*f+i];
            } else {
                // Disjoint payloads. Invert n copies of each support position.
                for (int k=0;k<6;++k) for (int r=0;r<n;++r) x[p[4*k+r]]=-x[p[4*k+r]];
            }
            auto name=std::to_string(seed)+"-"+std::to_string(n);
            inspect(x,truth,name,false);
            if (seed>=7020000) {
                for (auto& v:x) v=-v;
                inspect(x,truth,name+"-neg",false);
            }
        }
    }
}

int main(int argc,char** argv) {
    static_assert(sizeof(complex_t)==8);
    if (argc==1) {
        for (int k:support()) std::cout<<k<<' ';
        std::cout<<'\n';
        for (int i:mapping()) std::cout<<i<<' ';
        std::cout<<'\n';
        for (int i:mapping(200)) std::cout<<i<<' ';
        std::cout<<'\n';
        controls();
    }
    for (int i=1;i<argc;++i) {
        std::string d=argv[i];
        IQ x(N);
        std::ifstream f(d+"/eq.stream",std::ios::binary);
        check(bool(f.read(reinterpret_cast<char*>(x.data()),N*sizeof(complex_t))));
        inspect(x,read_bytes(d+"/truth"),d,true);
    }
}
