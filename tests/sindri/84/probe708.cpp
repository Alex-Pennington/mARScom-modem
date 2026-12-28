// First-block shadow replay. Alter the probe reference only in the SNR estimate.
#include "modem/m110a_codec.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <stdexcept>
using namespace m110a;
using Soft = std::vector<soft_bit_t>;
using IQ = std::vector<complex_t>;

static void check(bool ok) { if (!ok) throw std::runtime_error("708 invariant"); }

template<class T> static int diff(const T& a, const T& b) {
    check(a.size()==b.size());
    int count=0;
    for (size_t k=0; k<a.size(); ++k) count+=a[k]!=b[k];
    return count;
}

static std::vector<int> decode(const Soft& m) {
    check(m.size()==1440);
    ViterbiDecoder decoder;
    std::vector<int> bits;
    for (int k=0; k<1440; k+=2) {
        int bit=decoder.decode_soft(m[k],m[k+1]);
        if (bit>=0) bits.push_back(bit);
    }
    check(bits.size()==686);
    return bits;
}

int main(int argc, char** argv) {
    check(argc==2);
    std::string path(argv[1]);
    IQ x(11520);
    std::ifstream in(path+"/eq.stream",std::ios::binary);
    check(bool(in.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(complex_t))));
    M110ACodec c(ModeId::M150L);
    check(c.probe_phase_offset(x)==0);
    IQ adjusted=x;
    int count=0;
    for (int frame : {286,287}) {
        int w=frame==286 ? c.config().d1_sequence : c.config().d2_sequence;
        for (int j=0; j<16; ++j) {
            int p=w & (j%8);
            if (p==1 || p==2 || p==4 || p==7) {
                adjusted[40*frame+20+j]*=-1.f;
                ++count;
            }
        }
    }
    check(count==16);
    float a=c.estimate_snr_from_probes(x), b=c.estimate_snr_from_probes(adjusted);
    Soft sa,sb;
    c.demap_frames(x,0,288,0,DecodeOptions::snr_weighted(a),sa);
    c.demap_frames(x,0,288,0,DecodeOptions::snr_weighted(b),sb);
    check(sa.size()==5760);
    auto ma=c.block_viterbi_input(sa), mb=c.block_viterbi_input(sb);
    auto da=decode(ma), db=decode(mb);
    std::ifstream native(path+"/plain.stream.bin",std::ios::binary);
    unsigned char bytes[86];
    check(bool(native.read(reinterpret_cast<char*>(bytes),sizeof(bytes))));
    for (size_t j=0; j<da.size(); ++j) check(da[j]==((bytes[j/8]>>(j%8))&1));
    std::cout<<std::setprecision(9)<<a<<' '<<b<<' '<<diff(sa,sb)<<' '<<diff(ma,mb)<<' '<<diff(da,db)<<'\n';
}
