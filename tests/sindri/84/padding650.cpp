// Offline 150L endpoint evidence. No correction or receiver feedback.
#include "modem/m110a_codec.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
using namespace m110a;
using IQ=std::vector<complex_t>;
using Bytes=std::vector<uint8_t>;
using Soft=std::vector<soft_bit_t>;
constexpr size_t block=288*40;

static std::vector<int> bits(const Bytes& x) {
    std::vector<int> v;
    for (auto b:x) for (int i=0;i<8;++i) v.push_back((b>>i)&1);
    return v;
}

struct View {
    Soft combined,raw;
    Bytes decoded;
    View(const IQ& x,int offset,DecodeOptions opts) {
        M110ACodec c(ModeId::M150L);
        MultiModeInterleaver il(c.config().interleaver);
        Soft soft;
        c.demap_frames(x,0,x.size()/40,offset,opts,soft);
        size_t n=c.block_size();
        if (n!=5760) throw std::runtime_error("mode");
        while (soft.size()%n) soft.push_back(0);
        for (size_t k=0;k<soft.size();k+=n) {
            Soft section(soft.begin()+k,soft.begin()+k+n);
            auto v=c.block_viterbi_input(section);
            auto r=il.deinterleave(section);
            combined.insert(combined.end(),v.begin(),v.end());
            raw.insert(raw.end(),r.begin(),r.end());
        }
        ViterbiDecoder vit;
        Bytes output;
        vit.decode_block(combined,output,true);
        decoded=c.bits_to_bytes(output);
    }
};

struct Count {
    int neg=0,zero=0;
    void add(int v) { neg+=v<0; zero+=v==0; }
};

static void inspect(const std::string& id,const IQ& x,const Bytes& truth) {
    const auto marker=bits({0xd2,0xa6,0xa5,0x4d}),ref=bits(truth);
    M110ACodec c(ModeId::M150L);
    int native=c.probe_phase_offset(x);
    auto opts=DecodeOptions::snr_weighted(c.estimate_snr_from_probes(x));
    View v[]={View(x,native,opts),View(x,4-native,opts)};
    if (v[0].decoded!=c.decode_with_probes(x,opts,nullptr,true))
        throw std::runtime_error("native parity");
    for (int side:{0,1}) {
        auto d=bits(v[side].decoded);
        auto it=std::search(d.begin(),d.end(),marker.begin(),marker.end());
        int p=it==d.end() ? -1 : int(it-d.begin());
        int errors=-1,tail=-1,n=0;
        Count a,b,rep;
        std::string state="absent";
        if (p>=0) {
            int first=p+176,end=(first+719)/720*720;
            if (p<=int(ref.size())) {
                errors=0;
                for (int j=0;j<p;++j) errors+=ref[j]!=d[j];
            }
            if (first<=int(d.size())) tail=std::count(it+32,it+176,1);
            if (size_t(end/720)*block>x.size()) state="incomplete";
            else if (first==end) state="empty";
            else {
                n=2*(end-first);
                for (int j=2*first;j<2*end;++j) {
                    a.add(v[side].combined.at(j));
                    b.add(v[1-side].combined.at(j));
                    for (int r=0;r<4;++r) rep.add(v[side].raw.at(8*(j/2)+2*r+j%2));
                }
                state=tail!=0 ? "tail" : a.neg ? "negative" : a.zero ? "erased" : "positive";
            }
        }
        std::cout<<id<<' '<<native<<' '<<side<<' '<<p<<' '<<errors<<' '<<tail<<' '<<n
                 <<' '<<a.neg<<' '<<a.zero<<' '<<rep.neg<<' '<<rep.zero<<' '<<b.neg
                 <<' '<<b.zero<<' '<<state<<'\n';
    }
}

static Bytes payload(int seed,int n) {
    std::mt19937 rng(seed);
    Bytes b(n);
    for (auto& x:b) x=uint8_t(rng()&255u);
    return b;
}

static Bytes decoy(Bytes b) {
    const Bytes inv={0x2d,0x59,0x5a,0xb2};
    std::copy(inv.begin(),inv.end(),b.begin()+178);
    std::fill(b.begin()+182,b.end(),255);
    return b;
}

static IQ tx(const Bytes& b,bool marked) {
    M110ACodec c(ModeId::M150L);
    return c.encode_bits_with_probes(bits(b),marked);
}

int main(int argc,char** argv) {
    for (int i=1;i<argc;++i) {
        std::string dir=std::string(argv[i])+"/";
        std::ifstream f(dir+"truth",std::ios::binary),g(dir+"eq.file",std::ios::binary|std::ios::ate);
        long size=g.tellg();
        if (!f || size<1 || size%sizeof(complex_t)) throw std::runtime_error("extent");
        IQ x(size/sizeof(complex_t));
        g.seekg(0);
        if (!g.read(reinterpret_cast<char*>(x.data()),size)) throw std::runtime_error("read");
        inspect(argv[i],x,Bytes(std::istreambuf_iterator<char>(f),{}));
    }
    if (argc>1) return 0;
    for (int seed:{6490201,6490202}) {
        auto b=decoy(payload(seed,200));
        inspect(std::to_string(seed)+"-old",tx(b,false),b);
    }
    for (int seed:{6500101,6500102}) {
        auto base=payload(seed,300);
        auto run=[&](std::string name,const Bytes& b,bool mark,int cut=0) {
            auto x=tx(b,mark);
            if (cut==1) x.resize(x.size()-40);
            if (cut==2) {
                if (x.size()<=3*block) throw std::runtime_error("cut");
                x.resize(3*block);
            }
            if (name=="negative") for (auto& z:x) z=-z;
            if (name=="startup") for (int f=0;f<5;++f)
                for (int i=20;i<40;++i) x[40*f+i]=-x[40*f+i];
            inspect(std::to_string(seed)+"-"+name,x,b);
        };
        auto first=[&](int n){return Bytes(base.begin(),base.begin()+n);};
        for (int n:{178,200,247,248,249}) run("m"+std::to_string(n),first(n),true);
        run("negative",first(200),true);
        run("startup",first(200),true);
        run("partial",first(200),true,1);
        run("boundary",first(249),true,2);
        run("legacy",first(200),false);
        run("short",decoy(first(200)),false);
        run("long",decoy(first(269)),false);
        run("cut",decoy(base),false,2);
        run("control",base,false,2);
    }
}
