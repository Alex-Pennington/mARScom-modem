// Research-only post-DFE 4800S sign diagnostic on public 620b stage exports.
// Not an RX patch: match native max-log distance arithmetic, retain its
// negative sign before int8 quantization (exact zero remains hard zero).
#include "modem/m110a_codec.h"
#include "modem/soft_demapper.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <cstdio>
#include <vector>
using namespace m110a;
int main(int argc,char** argv) {
    for(int a=1;a<argc;a++){
        std::ifstream f(argv[a],std::ios::binary);
        std::vector<complex_t> v;
        for(int i=0;i<1440;i++){float x,y;if(!f.read(reinterpret_cast<char*>(&x),4)||!f.read(reinterpret_cast<char*>(&y),4))return 2;
            v.emplace_back(x,y);}
        if(f.peek()!=EOF)return 3;
        M110ACodec codec(ModeId::M4800S);
        if(codec.block_size()!=2880||codec.probe_phase_offset(v)!=0||!codec.uncoded())return 4;
        DataScramblerFixed scr;
        std::vector<soft_bit_t> sign;
        for(int i=0;i<1440;i++){
            int sc=scr.next();
            if(i%48>=32)continue;
            float angle=-sc*(M_PI/4.0f);
            complex_t z=v[i]*complex_t(std::cos(angle),std::sin(angle));
            for(int bit=0;bit<3;bit++){
                float d0=1e30f,d1=1e30f;
                for(int j=0;j<8;j++){
                    float d=std::norm(z-PSK8_CONSTELLATION[j]);
                    if(gray::INV_MGD3[j]&(1<<(2-bit)))d1=std::min(d1,d);
                    else d0=std::min(d0,d);
                }
                sign.push_back(d1<d0?-1:d1>d0?1:0);
            }
        }
        if(sign.size()!=2880)return 5;
        auto d=codec.block_viterbi_input(sign);
        if(d!=sign)return 6; // this 4800S bypass mapping
        std::ofstream out(std::string(argv[a])+".sign",std::ios::binary);
        out.write(reinterpret_cast<const char*>(d.data()),d.size());
    }
}
