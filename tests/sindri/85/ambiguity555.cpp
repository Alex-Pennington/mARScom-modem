// SPDX-License-Identifier: GPL-3.0-or-later
// Public deterministic component property: two distinct payload lengths
// can transmit exactly the same first coded interleaver block.
#include "appc_tx.h"
#include "tables.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <random>
#include <numeric>

using namespace appc;
int main() {
  TxConfig cfg;
  cfg.mode={Rate::R6400,Intlv::S};
  const size_t block=info_bits_per_block(cfg.mode)/8;
  std::mt19937 rng(5551701);
  for(size_t n : {size_t(8),size_t(128),block-6,block-4}) {
    std::vector<uint8_t> terminal(n);
    for(auto& v:terminal)v=uint8_t(rng());
    // Construct an equally legitimate longer local-generator bit sequence.
    // The first block's entire DATA + appended EOM + fill is identical;
    // only after that block can the two transmissions differ.
    std::vector<uint8_t> continuation=terminal;
    continuation.resize(block,0);
    for(int j=0;j<32;++j)
      continuation[n+j/8] |= ((kEom>>(31-j))&1u)<<(j%8);
    for(int j=0;j<64;++j)continuation.push_back(uint8_t(rng()));
    const auto a=tx_symbols(cfg,terminal);
    const auto b=tx_symbols(cfg,continuation);
    const size_t mismatch=std::inner_product(a.begin(),a.end(),b.begin(),size_t(0),
        std::plus<size_t>(),[](cf x,cf y){return size_t(x!=y);});
    assert(b.size()>a.size() && mismatch==0);
    std::printf("offset_bytes=%zu block_bytes=%zu terminal_symbols=%zu continuation_symbols=%zu common_symbol_mismatches=%zu\n",
        n,block,a.size(),b.size(),mismatch);
  }
}
