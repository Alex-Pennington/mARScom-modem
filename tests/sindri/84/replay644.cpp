// Standalone attribution only. No data is returned to a receiver or judge.
#include "frame644.h"
#include "modem/m110a_codec.h"
#include <cstdio>
#include <cstring>
#include <fstream>
#include <stdexcept>
#include <string>

using namespace m110a;
using V = std::vector<complex_t>;
using C = std::complex<double>;

static void check(bool ok, const char* what) {
    if (!ok) throw std::runtime_error(what);
}

static V load(const std::string& path, size_t size) {
    static_assert(sizeof(complex_t)==8);
    V v(size);
    std::ifstream f(path, std::ios::binary);
    check(bool(f.read(reinterpret_cast<char*>(v.data()),size*8)), "short capture");
    return v;
}

static C projection(const V& x, const V& y, int first, int last, bool probes) {
    double a=0,b=0;
    C dot{};
    for (int i=first; i<last; ++i) {
        if (probes && i%40<20) continue;
        dot += C(x.at(i))*std::conj(C(y.at(i)));
        a += std::norm(C(x.at(i)));
        b += std::norm(C(y.at(i)));
    }
    check(a*b>0,"no power");
    return dot/std::sqrt(a*b);
}

static V ref(bool common) {
    V v;
    for (int i=0; i<(common ? 288 : 32); ++i) {
        int base=common ? FrameDfe::psymbol()[FrameDfe::p_c_seq()[i/32]][i%8] : 0;
        v.push_back(FrameDfe::PSK8()[(base+FrameDfe::pscramble()[i%32])&7]);
    }
    return v;
}

static double quality(const FrameDfeOutput& out, int start, int stop) {
    double err=0,power=0;
    for (int i=start; i<stop; ++i) {
        auto f=out.probe_frames.at(i);
        check(f[0]==(i+1)*40,"span");
        err+=f[1]; power+=f[2];
    }
    return 10*std::log10(power/err);
}

// Feed-forward response before any decisions, adaptation or feedback.
// Keep every 11-tap window entirely inside its own known interval.
static C fixed(const V& x, const V& y, const V& taps, int width, int start, int stop) {
    V a,b;
    for (int i=start; i<stop; i+=width) {
        int end=i+(width==40 ? 40 : width);
        for (int j=i+(width==40 ? 20 : 0)+5; j<end-5; ++j) {
            complex_t sum{};
            for (int k=-5; k<=5; ++k) sum+=taps.at(k+5)*x.at(j+k);
            a.push_back(sum);
            b.push_back(y.at(j));
        }
    }
    return projection(a,b,0,int(a.size()),false);
}

int main(int argc, char** argv) {
    check(argc==4,"prefix, native quality, native offset");
    std::string p=argv[1];
    V pre=load(p+".pre",480), ctx=load(p+".ctx",32), prior=load(p+".prior",3);
    V raw=load(p+".raw",34560), eq=load(p+".eq",34560), tx=load(p+".tx",1440);
    V buf=prior;
    buf.insert(buf.end(),ctx.begin(),ctx.end());
    buf.insert(buf.end(),raw.begin(),raw.end());
    M110ACodec codec(ModeId::M150L);
    V negative=tx;
    for (auto& x:negative) x=-x;
    check(codec.probe_phase_offset(tx)==0 && codec.probe_phase_offset(negative)==4,"sign controls");
    const V common=ref(true);
    auto initial=projection(pre,common,0,288,false);
    FrameDfe seed(20,20,288,pre,false,ctx,1440,4);
    // Reconstruct the native least-squares fit separately. Verify the actual state.
    DFE fit(FrameDfe::config(false,true));
    check(fit.fit_least_squares(pre,common,5,288) && fit.ff_taps()==seed.dfe_.ff_taps()
          && fit.fb_taps()==seed.dfe_.fb_taps(),"fit");
    auto taps=fit.ff_taps();
    int peak=int(std::max_element(taps.begin(),taps.end(),[](auto a,auto b){
        return std::norm(a)<std::norm(b);})-taps.begin())-5;
    auto tap=taps.at(peak+5);
    std::printf("fit %.5f %.5f %d %.5f %.5f\n",initial.real(),initial.imag(),peak,tap.real(),tap.imag());
    auto before=fixed(pre,common,taps,288,0,288);
    auto zero=fixed(ctx,ref(false),taps,32,0,32);
    auto first=fixed(raw,tx,taps,40,0,200), rest=fixed(raw,tx,taps,40,200,1440);
    std::printf("fixed %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f\n",
        before.real(),before.imag(),zero.real(),zero.imag(),
        first.real(),first.imag(),rest.real(),rest.imag());
    for (std::string arm:{"native","early","late","empty","align","sham","flip","step","alignedstep"}) {
        int shift=arm=="early" ? -1 : arm=="late" ? 1 : 0;
        auto it=buf.begin()+35+shift;
        V data(it,it+(shift ? 1480 : 34560)), context(it-32,it);
        // Secondary attribution. Rotate the entire input at fixed timing,
        // using only the known context. Compare opposite direction and pi.
        if (arm=="align" || arm=="alignedstep" || arm=="sham" || arm=="flip") {
            auto rot=arm=="flip" ? complex_t(-1,0) :
                complex_t(((arm=="align" || arm=="alignedstep") ? std::conj(zero) : zero)/std::abs(zero));
            for (auto& x:data) x*=rot;
            for (auto& x:context) x*=rot;
        }
        if (arm=="step" || arm=="alignedstep")
            for (auto& x:data) x=-x;
        auto dfe=seed;
        dfe.pre_data_=arm=="empty" ? V{} : context;
        FrameDfeOutput out;
        dfe.advance(data,!shift,out);
        check(out.symbols.size()==(shift ? 1440 : 34560),"lookahead");
        auto& result=out.symbols;
        double q=quality(out,0,36);
        int off=codec.probe_phase_offset(result);
        if (arm=="native") {
            check(!std::memcmp(result.data(),eq.data(),34520*8),"equalized bytes");
            check(float(q)==std::stof(argv[2]) && off==std::stoi(argv[3]),"native scores");
        }
        // Fixed timing only. End the capture at block three with native
        // EOF padding for lookahead. Check the prefix against the full trace.
        if (!shift) {
            M110ACodec reader(ModeId::M150L);
            auto opts=DecodeOptions::snr_weighted(reader.estimate_snr_from_probes(result));
            auto b=reader.decode_with_probes(result,opts,nullptr,true);
            check(b.size()>=204,"short prefix");
            if (arm=="native") {
                std::vector<uint8_t> base(204);
                std::ifstream f(p+".native",std::ios::binary);
                check(f.read(reinterpret_cast<char*>(base.data()),204) &&
                      std::equal(base.begin(),base.end(),b.begin()),"prefix mismatch");
            }
            std::ofstream stream(p+".644-"+arm,std::ios::binary);
            check(bool(stream.write(reinterpret_cast<const char*>(b.data()),204)), "prefix write");
        }
        auto z=projection(context,ref(false),0,32,false);
        auto r=projection(data,tx,0,200,true), s=projection(data,tx,200,1440,true);
        auto e=projection(result,tx,0,200,true), l=projection(result,tx,200,1440,true);
        std::printf("%s %d %.6f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f\n",
            arm.c_str(),off,q,z.real(),z.imag(),r.real(),r.imag(),s.real(),s.imag(),
            e.real(),l.real(),quality(out,0,5),quality(out,5,36));
    }
}
