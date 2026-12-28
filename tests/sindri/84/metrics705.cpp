// Emit a diagnostic score for one first block. No truth, audio or end-marker input.
#include "modem/m110a_codec.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <stdexcept>
using namespace m110a;
using Soft = std::vector<soft_bit_t>;
using IQ = std::vector<complex_t>;

static void check(bool ok) { if (!ok) throw std::runtime_error("705 invariant"); }

static std::pair<Soft,Soft> score(const std::string& path) {
    IQ x(11520);
    std::ifstream in(path+"/eq.stream",std::ios::binary);
    check(bool(in.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(complex_t))));
    M110ACodec c(ModeId::M150L);
    check(c.probe_phase_offset(x)==0);
    Soft soft;
    c.demap_frames(x,0,288,0,DecodeOptions::snr_weighted(c.estimate_snr_from_probes(x)),soft);
    auto metric=c.block_viterbi_input(soft);
    check(soft.size()==5760 && metric.size()==1440);
    ViterbiDecoder decoder;
    ConvEncoder encoder;
    Soft mask(5760);
    int n=0,bad=0;
    for (int i=0;i<1440;i+=2) {
        int b=decoder.decode_soft(metric[i],metric[i+1]);
        if (b<0) continue;
        auto pair=encoder.encode_bit(b);
        for (int v:{int(pair.first),int(pair.second)}) {
            int sign=v ? -1 : 1;
            bool mismatch=sign*metric[n]<0;
            bad+=mismatch;
            for (int j=0;j<4;++j) mask[8*(n/2)+2*j+n%2]=sign*(mismatch ? 2 : 1);
            ++n;
        }
    }
    check(n==1372);
    MultiModeInterleaver il(c.config().interleaver);
    auto tags=il.interleave(mask);
    DataScramblerFixed scr;
    double agree=0,oppose=0;
    for (int i=0;i<11520;++i) {
        auto ref=std::polar(1.f,float(scr.next()*std::acos(-1.)/4));
        if (i%40>=20) continue;
        int tag=tags[20*(i/40)+i%40];
        double y=std::real(x[i]*std::conj(ref))*(tag<0 ? -1 : 1);
        if (std::abs(tag)==1) agree+=y;
        if (std::abs(tag)==2) oppose-=y;
    }
    check(bad<n && agree>0);
    double ratio=bad ? (oppose/bad)/(agree/(n-bad)) : 0;
    std::cout<<bad<<' '<<std::setprecision(10)<<ratio<<' '<<(ratio>.85)<<' ';
    return {soft,metric};
}

static int diff(const Soft& a,const Soft& b) {
    int n=0;
    check(a.size()==b.size());
    for (size_t i=0;i<a.size();++i) n+=a[i]!=b[i];
    return n;
}

int main(int argc,char** argv) {
    check(argc==3);
    auto a=score(argv[1]);
    auto b=score(argv[2]);
    std::cout<<diff(a.first,b.first)<<' '<<diff(a.second,b.second)<<'\n';
}
