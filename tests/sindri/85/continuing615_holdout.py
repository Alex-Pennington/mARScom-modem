"""615b: frozen disjoint transfer and orphan-coded-data challenge.

Uses exactly the 615 held mask/cuts, no retuning after 615 outcomes.
An orphan is not a protocol-valid second transmission: it omits preamble
and is deliberately aligned to the next data-grid frame, a physical
interference/ambiguity stress case, not a field rate.
"""
import argparse
from pathlib import Path
import continuing615 as p

# 4 natural channel groups, 2 deliberately aligned orphan controls.
p.FRESH=((6151101,'poor',36,'same'),(6151102,'poor',33,'same'),
         (6151103,'moderate',36,'decoy'),(6151104,'poor',36,'null'),
         (6151105,'awgn',36,'coded'),(6151106,'good',36,'coded'))
# Generate an unrelated 2-block TX waveform, use ONLY its late data block,
# omit the entire preamble and first block, and keep the first actual TX
# short. The isolated renderer is independent; filter edges are retained.
p.HARNESS=p.r(p.HARNESS,'''    if(family=="decoy")nb.resize((kSyncLen+kModeBlockLen+4*kFrameLen)*4);
    if(family!="null")bb.insert(bb.end(),nb.begin(),nb.end());''','''    if(family=="decoy")nb.resize((kSyncLen+kModeBlockLen+4*kFrameLen)*4);
    if(family=="coded"){
      std::vector<uint8_t> orphan(block+137);
      for(auto& v:orphan)v=uint8_t(g());
      auto raw=tx_baseband(nxt,orphan);
      const size_t base=(kSyncLen+kModeBlockLen+intlv_frames(tx.mode.intlv)*kFrameLen)*4;
      if(base>=raw.size())std::abort();
      // Remove only pulse-shaper terminal extension, not a transmitted symbol.
      const size_t end=size_t(tx.lead_silence_s*kTxRate)+tx_symbols(tx,bytes).size()*4;
      if(end>bb.size())std::abort();
      bb.resize(end);
      bb.insert(bb.end(),raw.begin()+base,raw.end());
    } else if(family!="null")bb.insert(bb.end(),nb.begin(),nb.end());''')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--summarize',action='store_true');a=ap.parse_args();out=a.out.resolve()
    if a.summarize:p.summarize(out)
    else:out.mkdir(parents=True,exist_ok=False);p.build(a.root.resolve(),out);p.run(out)
