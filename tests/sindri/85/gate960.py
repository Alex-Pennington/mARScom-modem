"""Trace quality vetoes, without releasing private probe failures."""
import json
from pathlib import Path
import tempfile

from busy959 import build, edit, replay


def gate(src):
    anchor = 'bu.clean = ok;'
    return edit(src, anchor, r'''
    if (m.rate == Rate::R3200 || m.rate == Rate::R6400) {
      int ri = int(m.rate)-1;
      int mask = (!bu.eom_seen || bu.blocks.empty()) ? 1 : 0;
      double hard = 0, soft = 0, low = 1e9;
      for (const auto& b : bu.blocks) {
        if (!(b.raw_ber >= 0 && b.raw_ber <= cfg.clean_max_raw_ber)) mask |= 2;
        if (!(b.snr_db >= cfg.clean_min_snr_db[ri])) mask |= 4;
        if (!(b.erased <= cfg.clean_max_erased_frac*double(fpb*kDataLen))) mask |= 8;
        if (!(b.soft_ber >= 0 && b.soft_ber <= cfg.clean_max_soft_ber[ri])) mask |= 16;
        hard = std::max(hard,b.raw_ber);
        soft = std::max(soft,b.soft_ber);
        low = std::min(low,b.snr_db);
      }
      if (bu.probes > 0 && bu.probe_sign_errors*100 > cfg.max_probe_sign_errors_frac_pct*bu.probes)
        mask |= 32;
      if ((mask==0) != ok) std::abort();
      int errors = -1;
      if (ri == 0 && bu.eom_seen && bu.bits.size()==512 && bu.bytes.size()==64) {
        errors = 0;
        for (auto byte : bu.bytes) errors += __builtin_popcount(unsigned(byte)^0xa5u);
      }
      std::fprintf(stderr,"GATE %ld %d %d %d %d %.9g %.9g %.9g %d %d\n",
          origin+n0,ri,errors,mask,int(assisted),hard,low,soft,bu.probe_sign_errors,bu.probes);
    }
    ''' + anchor)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(root, instrument=gate)
        for seed in (9590101, 9600101):
            for row in replay(root, seed, 27):
                print(json.dumps(row), flush=True)
