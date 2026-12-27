// Observation-only (no RX choice): compare pre/post-DFE signs and pilot-only phase.
#include "modem/m110a_codec.h"
#include "modem/soft_demapper.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace m110a;
using V=std::vector<complex_t>;
V read(const std::string& f) {
    std::ifstream in(f,std::ios::binary);V v;
    for(int i=0;i<1440;i++){
        float x,y;if(!in.read(reinterpret_cast<char*>(&x),4)||!in.read(reinterpret_cast<char*>(&y),4))throw 1;
        v.emplace_back(x,y);
    }if(in.peek()!=EOF)throw 2;return v;
}
std::array<int8_t,3> bits(complex_t z){
    std::array<int8_t,3> b{};
    for(int bit=0;bit<3;bit++){
        float d0=1e30f,d1=1e30f;
        for(int j=0;j<8;j++){
            float d=std::norm(z-PSK8_CONSTELLATION[j]);
            if(gray::INV_MGD3[j]&(1<<(2-bit)))d1=std::min(d1,d);else d0=std::min(d0,d);
        }
        b[bit]=d1<d0?1:0;
    }
    return b;
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    const std::string p=argv[1];auto raw=read(p+"_raw.bin"),ph=read(p+"_phase.bin"),eq=read(p+"_eq.bin");
    M110ACodec codec(ModeId::M4800S);
    if(!codec.uncoded()||codec.block_size()!=2880)return 3;
    const int po=codec.probe_phase_offset(eq);
    std::array<int,1440> sc{};DataScramblerFixed scr;
    for(auto& x:sc)x=scr.next();
    std::array<std::complex<double>,30> unit{};
    for(int f=0;f<30;f++){
        std::complex<double> h{};double n=0;
        for(int k=32;k<48;k++){
            int i=f*48+k;h+=std::complex<double>(raw[i]*std::conj(PSK8_POINTS[sc[i]]));n+=std::abs(raw[i]);
        }
        if(n>0&&std::abs(h)>=0.70*n)unit[f]=h/std::abs(h);
    }
    std::ofstream out(p+"_shadow.bin",std::ios::binary);
    for(int f=0;f<30;f++){
        const auto x=unit[f==0?1:f-1],y=unit[f];
        bool use=std::abs(x)>0&&std::abs(y)>0&&std::abs(std::arg(x*std::conj(y)))<=M_PI/8;
        auto pilot=use?std::polar(1.f,float(-std::arg(x+y))):complex_t(1,0);
        for(int k=0;k<32;k++){
            int i=f*48+k;
            const auto derot=std::polar(1.f,float(-sc[i]*(M_PI/4.0f)));
            const auto native=std::polar(1.f,float(-po*(M_PI/4.0f)));
            auto a=bits(eq[i]*native*derot),b=bits(ph[i]*native*derot),c=bits(raw[i]*pilot*derot);
            for(int j=0;j<3;j++){const int8_t v[3]={a[j],b[j],use?c[j]:int8_t(2)};out.write(reinterpret_cast<const char*>(v),3);}
        }
    }
}
