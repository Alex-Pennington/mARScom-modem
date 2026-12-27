// 623: independent exact terminated max-log path vs committed 75L scored path.
// Observe only; truth read solely after native/global paths and margins computed.
#include "m110a/m75_codec.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <limits>
#include <vector>
using namespace m110a;
using A=std::array<double,64>;
constexpr double NEG=-1e300;
int next(int s,int b){return (s>>1)|(b<<5);}
std::array<int,2> enc(int s,int b){
    int x=s|(b<<6);return {__builtin_parity(x&0x5B),__builtin_parity(x&0x79)};
}
double metric(const std::vector<soft_bit_t>& c,size_t k,int s,int b){
    auto z=enc(s,b);return (1-2*z[0])*double(c[2*k])+(1-2*z[1])*double(c[2*k+1]);
}
struct Result{std::vector<uint8_t> bits;std::vector<std::array<double,2>> best;double score;};
Result global(const std::vector<soft_bit_t>& c) {
    size_t n=c.size()/2;assert(n>6 && c.size()==2*n);
    std::vector<A> alpha(n+1);
    std::vector<std::array<uint8_t,64>> prev(n);
    for(auto& a:alpha)a.fill(NEG);
    alpha[0][0]=0;
    for(size_t k=0;k<n;k++)for(int s=0;s<64;s++)for(int b=0;b<2;b++){
        int ns=next(s,b);double v=alpha[k][s]+metric(c,k,s,b);
        if(v>alpha[k+1][ns]){alpha[k+1][ns]=v;prev[k][ns]=s;}
    }
    Result r; r.score=alpha[n][0];r.bits.resize(n);r.best.resize(n);
    int s=0;
    for(size_t k=n;k-->0;){r.bits[k]=s>>5;s=prev[k][s];}
    assert(s==0);
    A beta;beta.fill(NEG);beta[0]=0;
    for(size_t k=n;k-->0;){
        A nb;nb.fill(NEG);r.best[k]={NEG,NEG};
        for(int s=0;s<64;s++)for(int b=0;b<2;b++){
            double v=metric(c,k,s,b)+beta[next(s,b)];
            nb[s]=std::max(nb[s],v);r.best[k][b]=std::max(r.best[k][b],alpha[k][s]+v);
        }
        assert(std::max(r.best[k][0],r.best[k][1])==r.score);
        beta=nb;
    }
    assert(beta[0]==r.score);return r;
}
double score(const std::vector<soft_bit_t>& c,const std::vector<uint8_t>& v,int* terminal=nullptr){
    assert(c.size()==2*v.size());int s=0;double total=0;
    for(size_t k=0;k<v.size();k++){assert(v[k]<2);total+=metric(c,k,s,v[k]);s=next(s,v[k]);}
    if(terminal)*terminal=s;
    return total;
}
std::vector<uint8_t> invert(const std::vector<uint8_t>& coded){
    int s=0;std::vector<uint8_t> v;
    for(size_t i=0;i<coded.size();i+=2){
        int b=-1;
        for(int j=0;j<2;j++){auto e=enc(s,j);if(e[0]==coded[i]&&e[1]==coded[i+1]){assert(b<0);b=j;}}
        assert(b>=0);v.push_back(b);s=next(s,b);
    }
    return v;
}
void unit(){
    for(int seed=0;seed<16;seed++){
        std::vector<soft_bit_t> c(20);
        for(size_t j=0;j<c.size();j++)c[j]=(int((j+1)*(seed+3)*79)%255)-127;
        auto r=global(c);
        std::vector<std::array<double,2>> best(10,{NEG,NEG});
        double mx=NEG;
        for(int u=0;u<16;u++){
            std::vector<uint8_t> v(10);
            for(int k=0;k<4;k++)v[k]=(u>>k)&1;
            double a=score(c,v);mx=std::max(mx,a);
            for(int k=0;k<10;k++)best[k][v[k]]=std::max(best[k][v[k]],a);
        }
        assert(mx==r.score && best==r.best && score(c,r.bits)==mx);
    }
    puts("UNIT terminated brute-force 16/16");
}
int main(int argc,char**argv){
    unit();
    for(int j=1;j<argc;j++){
        std::ifstream f(argv[j],std::ios::binary);int32_t h[4];
        if(!f.read(reinterpret_cast<char*>(h),sizeof h)||h[2]<=0||h[2]!=h[3]||h[2]%2)return 2;
        std::vector<soft_bit_t> c(h[2]);std::vector<uint8_t> re(h[2]),truth(h[3]);
        if(!f.read(reinterpret_cast<char*>(c.data()),h[2])||!f.read(reinterpret_cast<char*>(re.data()),h[2])||
           !f.read(reinterpret_cast<char*>(truth.data()),h[3])||f.peek()!=EOF)return 3;
        auto native=invert(re);auto g=global(c);auto rel=m75::bit_reliability(c,true);
        int term=0;double native_score=score(c,native,&term);assert(score(c,g.bits)==g.score);
        assert(m75::reencode(native)==std::vector<int>(re.begin(),re.end()));
        if(term==0)assert(g.score>=native_score);
        std::vector<uint8_t> finite;ViterbiDecoder vd;vd.decode_block(c,finite,true);
        assert(finite.size()==native.size());
        int finite_diff=0,negative=0,tied=0,changed=0;
        double min_margin=1e300,u=0;
        std::vector<double> margin(native.size());
        for(size_t k=0;k<native.size();k++){
            const double x=g.best[k][native[k]]-g.best[k][1-native[k]];
            assert(std::abs(x)==rel[k]);u+=std::exp(-rel[k]/8);
            margin[k]=x;
            if(k<3600){negative+=x<0;tied+=x==0;changed+=g.bits[k]!=native[k];min_margin=std::min(min_margin,x);}
            finite_diff+=finite[k]!=native[k];
        }
        // Truth scored after both paths and signed margins have been frozen.
        auto want=invert(truth);assert(want.size()==native.size() && want.size()>=3600);
        int ne=0,ge=0,wn=0,wz=0,wp=0;
        double min_wrong=1e300,max_wrong=-1e300;
        for(size_t k=0;k<3600;k++){
            if(native[k]!=want[k]){ne++;wn+=margin[k]<0;wz+=margin[k]==0;wp+=margin[k]>0;
                min_wrong=std::min(min_wrong,margin[k]);max_wrong=std::max(max_wrong,margin[k]);}
            ge+=g.bits[k]!=want[k];
        }
        auto eom=[](const auto& v){long e=m75::find_eom(v);return e>=0?e:m75::find_eom_tolerant(v);};
        printf("PATH %d %zu %d %d %.17g %d %d %d %d %d %d %d %d %.17g %.17g %.17g %.17g %ld %ld\n",
               h[0],native.size(),term,finite_diff,g.score-native_score,negative,tied,changed,ne,ge,wn,wz,wp,
               min_margin,ne?min_wrong:0.,ne?max_wrong:0.,u,eom(native),eom(g.bits));
    }
}
