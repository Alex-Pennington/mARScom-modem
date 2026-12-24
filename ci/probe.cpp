// Temporary: digest of each maths primitive over fixed inputs.
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <random>
typedef std::complex<double> cd;
static uint64_t h; static void add(double v){uint64_t b; std::memcpy(&b,&v,8); h=(h^b)*1099511628211ull; h^=h>>29;}
template<class F> void t(const char*n,F f){std::mt19937_64 g(7); h=1469598103934665603ull; for(int i=0;i<2000000;i++){
  double a=double(g()>>11)*0x1p-53*20-10,b=double(g()>>11)*0x1p-53*20-10,c=double(g()>>11)*0x1p-53*20-10,d=double(g()>>11)*0x1p-53*20-10; f(a,b,c,d);} std::printf("PRB %s %016llx\n",n,(unsigned long long)h);}
extern "C" double cabs_same(double,double);
int main(){
 t("same",[](double a,double b,double,double){add(cabs_same(a,b));});
 t("same_small",[](double a,double b,double,double){add(cabs_same(a*1e-9,b));});
 t("hypot_small",[](double a,double b,double,double){add(std::abs(cd(a*1e-9,b)));});
 t("exp",[](double a,double,double,double){add(std::exp(a));});
 t("log1p",[](double a,double,double,double){add(std::log1p(std::fabs(a)));});
 t("log",[](double a,double,double,double){add(std::log(std::fabs(a)));});
 t("sin",[](double a,double,double,double){add(std::sin(a));});
 t("cos",[](double a,double,double,double){add(std::cos(a));});
 t("pow10",[](double a,double,double,double){add(std::pow(10.0,a));});
 t("atan2",[](double a,double b,double,double){add(std::atan2(a,b));});
 t("hypot",[](double a,double b,double,double){add(std::abs(cd(a,b)));});
 t("polar",[](double a,double b,double,double){cd z=std::polar(std::fabs(a),b);add(z.real());add(z.imag());});
 t("cexp",[](double a,double b,double,double){cd z=std::exp(cd(a,b));add(z.real());add(z.imag());});
 t("cmul",[](double a,double b,double c,double d){cd z=cd(a,b)*cd(c,d);add(z.real());add(z.imag());});
 t("cdiv",[](double a,double b,double c,double d){cd z=cd(a,b)/cd(c,d);add(z.real());add(z.imag());});
 t("sqrt",[](double a,double,double,double){add(std::sqrt(std::fabs(a)));});
 std::printf("PRB char_signed %d\n",int(char(-1)<0));
}
