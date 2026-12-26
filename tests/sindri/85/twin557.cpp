#include "appc_tx.h"
#include <algorithm>
#include <cassert>
#include <iostream>
#include <random>
using namespace appc;
int main() {
  TxConfig tx; tx.mode={Rate::R6400,Intlv::S}; 
  const size_t block=info_bits_per_block(tx.mode)/8;
  int checked=0;
  for(int c=0;c<2;++c) for(int j=2;j<=4;++j) for(int k=0;k<2;++k) {
    const unsigned seed=5570001+1000*c+100*j+k;
    std::mt19937 rng(0x561290adu ^ seed);
    const size_t suffix=4+rng()%(block/4);
    std::vector<uint8_t> longer(block+20+suffix);
    for(auto& b:longer)b=uint8_t(rng());
    const size_t pos=j==4?block-6:8+rng()%(block/4);
    auto shorter=longer; shorter.resize(pos);
    for(int n=0;n<32;++n){
      if(n%8==0)longer[pos+n/8]=0;
      longer[pos+n/8]|=((kEom>>(31-n))&1u)<<(n%8);
    }
    std::fill(longer.begin()+pos+4,longer.begin()+block,0);
    const auto a=tx_symbols(tx,shorter),b=tx_symbols(tx,longer);
    assert(b.size()>a.size() && std::equal(a.begin(),a.end(),b.begin()));
    ++checked;
  }
  std::cout<<checked<<" exact coded-symbol prefix twins\n";
}
