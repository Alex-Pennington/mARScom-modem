// Does a tie or a unique winner identify correctness at the Viterbi input?
#include "modem/m110a_codec.h"
#include <algorithm>
#include <iostream>
#include <random>
#include <stdexcept>
using namespace m110a;
using Bits = std::vector<uint8_t>;
using Soft = std::vector<soft_bit_t>;
static void check(bool ok) { if (!ok) throw std::runtime_error("703 codec control"); }

static Soft encode(const Bits& b) {
    ConvEncoder c;
    Soft v;
    for (auto x:b) {
        auto [a,z]=c.encode_bit(x);
        v.push_back(a ? -127 : 127);
        v.push_back(z ? -127 : 127);
    }
    return v;
}

static Bits decode(const Soft& v) {
    ViterbiDecoder decoder;
    Bits out;
    for (int i=0;i<1440;i+=2) {
        int b=decoder.decode_soft(v[i],v[i+1]);
        if (b>=0) out.push_back(b);
    }
    check(out.size()==686);
    return out;
}

int main() {
    for (int seed:{7030201,7030202}) {
        std::mt19937 gen(seed);
        Bits base(720);
        for (auto& bit:base) bit=gen()&1;
        for (int t:{2,102}) for (int x:{0,1}) for (int y:{0,1}) {
            auto data=base;
            data[t]=x;
            data[t+3]=y;
            auto twin=data;
            twin[t]^=1;
            auto v=encode(data),u=encode(twin);
            std::vector<int> positions;
            for (int i=0;i<1440;++i) if (v[i]!=u[i]) positions.push_back(i);
            check(positions.size()==10);
            for (int n:{4,5,6}) {
                auto a=v,b=u;
                for (int i=0;i<10;++i) {
                    int j=positions[i];
                    if (i<n) a[j]=-a[j];
                    else b[j]=-b[j];
                }
                check(a==b);
                auto bits=decode(a);
                auto expected=data;
                // Lower predecessor wins equality when paths merge.
                if (n==5 && y) {
                    expected[t]^=1;
                    expected[t+3]^=1;
                } else if (n==5) expected[t]=0;
                else if (n==6) expected[t]^=1;
                check(std::equal(bits.begin(),bits.end(),expected.begin()));
                std::cout<<seed<<' '<<t<<' '<<x<<' '<<y<<' '<<n<<' '
                         <<std::equal(bits.begin(),bits.end(),data.begin())<<' '
                         <<std::equal(bits.begin(),bits.end(),twin.begin())<<'\n';
            }
        }
    }
}
