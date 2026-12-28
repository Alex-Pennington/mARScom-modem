// I18 reporter calibration unit test, no waveform, FEC, station or delivery.
// Build only against the isolated, access-enabled phase B header in 639-results.md.
#include "modem/multimode_interleaver.h"
#include "equalizer/mmse_turbo.h"
#include <iomanip>
#include <iostream>
#include <stdexcept>

using namespace m110a;
using namespace m110a::mmse;

static void require(bool test) {
    if (!test) throw std::runtime_error("phase B calibration signature changed");
}

static void test(int phase, double variance) {
    MmseTurbo m(ModeId::M2400S,30,Options{});
    require(m.selected && m.u_==32 && m.P_==48 && m.nbm_==3 && !m.averaged && !m.track);
    m.Nf_=30;
    m.N_=m.Nf_*m.P_;
    m.pre_=m.post_=14;
    m.T_=29;
    m.sigma2_=variance;
    std::vector<cf> source, samples;
    for (size_t i=0; i<m.N_; ++i) {
        const cd x = MmseTurbo::pt((5*i+phase)%8);
        const cd noise = std::sqrt(variance)*MmseTurbo::pt((2*i+3*phase)%8);
        source.emplace_back(x);
        samples.emplace_back(x+noise);
    }
    m.setup(samples,nullptr);
    m.hf_.assign(m.Nf_,std::vector<cd>(m.T_,0));
    for (auto& h:m.hf_) h[m.pre_]=1;
    m.sm_.assign(m.N_,0);
    m.sv_.assign(m.N_,1);
    std::vector<float> llr(m.Nf_*m.u_*m.nbm_);
    std::vector<cf> out(m.N_);
    m.equalise(llr,out);
    require(m.stats.singular==0 && m.stats.symbols==960);
    double error=0, change=0;
    for (size_t i=0; i<m.N_; ++i) if (i%m.P_<size_t(m.u_)) {
        error+=std::norm(cd(out[i])-cd(source[i]));
        change=std::max(change,std::abs(cd(out[i])-cd(samples[i])));
    }
    error/=m.stats.symbols;
    const double want = std::max(1e-3,m.diagonal*variance);
    for (double v:m.fnoise_) require(std::abs(want-v)<1e-10);
    require(std::abs(error-variance)<1e-7 && change<1e-7);
    std::cout << std::fixed << std::setprecision(7)
              << phase << ' ' << m.diagonal << ' ' << variance << ' ' << error << ' '
              << change << ' ' << -10*std::log10(m.fnoise_.at(0)) << '\n';
}

int main() {
    for (int phase:{0,3})
        for (double variance:{0.2,0.1,0.001})
            test(phase,variance);
}
