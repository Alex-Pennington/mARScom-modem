// 617b: fixed code-order soft-decision cap ablation on existing native traces.
// No receive path changes, no truth-dependent decoding or codeword selection.
// Standalone replay of the scored extent; require cap=127 exact native reencode
// before interpreting any clipped arm.
#include "m110a/m75_codec.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>
using namespace m110a;
int main(int argc,char** argv) {
    for(int file=1;file<argc;++file) {
        std::ifstream f(argv[file],std::ios::binary);
        int32_t header[4];
        if(!f.read(reinterpret_cast<char*>(header),sizeof header))return 2;
        const int seed=header[0],n=header[2],nt=header[3];
        if(n<=0||nt<=0||n%2||nt%2)return 3;
        std::vector<soft_bit_t> code(n);
        std::vector<uint8_t> re(n),truth(nt);
        if(!f.read(reinterpret_cast<char*>(code.data()),n)||
           !f.read(reinterpret_cast<char*>(re.data()),n)||
           !f.read(reinterpret_cast<char*>(truth.data()),nt)||f.peek()!=EOF)return 4;
        for(int cap:{127,96,64,32}) {
            std::vector<soft_bit_t> clipped=code;
            for(auto& x:clipped)x=soft_bit_t(std::clamp(int(x),-cap,cap));
            ViterbiDecoder dec;
            std::vector<uint8_t> info;
            dec.decode_block(clipped,info,true);
            auto word=m75::reencode(info);
            if(word.size()!=size_t(n))return 5;
            long nerr=0,terr=0,oracle_delta=0;
            for(int j=0;j<n;++j) {
                nerr+=word[j]!=re[j];
                if(j<nt) {
                    terr+=word[j]!=truth[j];
                    oracle_delta+=((word[j]!=truth[j]) ? (word[j]?int(clipped[j]):-int(clipped[j])) : 0);
                }
            }
            long eom=m75::find_eom(info);
            if(eom<0)eom=m75::find_eom_tolerant(info);
            std::printf("%s %d %d %d %d %ld %ld %ld %ld\n",argv[file],seed,cap,n,nt,nerr,terr,eom,oracle_delta);
        }
    }
}
