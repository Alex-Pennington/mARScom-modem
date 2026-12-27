// Quantizer property check; candidate only, with independent min-distance reference.
#include "modem/soft_demapper.h"
#include <cassert>
#include <cstdio>
#include <limits>
using namespace m110a;
int main() {
    long long n=0, delta=0, ties=0;
    // All axes, adjacent boundaries, exact zero, and small offsets on a Cartesian lattice.
    for (float snr : {-20.f, -5.f, 0.f, 3.f, 10.f, 20.f}) {
        SNRWeightedDemapper8PSK d;
        d.set_snr(snr);
        for (int i=-128;i<=128;i++) for (int j=-128;j<=128;j++) {
            const complex_t x(i/64.f,j/64.f);
            const auto base=d.demap(x);
            const auto explicit_false=d.demap(x,false);
            const auto candidate=d.demap(x,true);
            assert(base==explicit_false);
            for (int b=0;b<3;b++) {
                float m[2]={std::numeric_limits<float>::max(),std::numeric_limits<float>::max()};
                for (size_t k=0;k<8;k++) {
                    int bit=(gray::INV_MGD3[k]>>(2-b))&1;
                    m[bit]=std::min(m[bit],std::norm(x-PSK8_CONSTELLATION[k]));
                }
                if (m[0]==m[1]) { assert(candidate[b]==0); ++ties; }
                assert((candidate[b]<0)==(m[1]<m[0]));
                const bool lost=base[b]==0 && m[1]<m[0];
                assert(candidate[b]==(lost?-1:base[b]));
                delta+=lost;
                ++n;
            }
        }
    }
    assert(delta>0 && ties>0);
    printf("decisions=%lld corrected_negative_zeros=%lld exact_ties=%lld\n",n,delta,ties);
}
