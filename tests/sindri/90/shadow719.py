"""Scratch frame-start copies. Compare stock against frozen taps and/or phase."""
from pathlib import Path
import sys
import residual712 as obs
from hold715 import LABELS

CASES = [('clean' if k % 2 else 'noise', 7190100+k) for k in range(1, 5)]

# Flags 1 and 2 freeze tap and phase adaptation respectively. Copy 0 checks parity.
STEP = r"""
        if (frames.empty() && m.rate == Rate::R12800) {
          for (int a=0; a<4; ++a) {
            Eq& e = shadow[a];
            std::vector<cd> v;
            e.regressor(r, k, v);
            cd z = e.output(v);
            if (!a && z != y) std::abort();
            cd d = decide(m.rate,z,par);
            bool use = !dd_frozen && std::norm(z-d)<dd_gate2;
            fr.used719[a] += use;
            if (a) fr.copy719[a-1].push_back(z);
            // Always advance past decisions. Discard only the named updates.
            e.update(v,z,d,use);
            if (a&1) {
              e.w=eq_start.w;
              e.P=eq_start.P;
            }
            if (a&2) {
              e.phase=eq_start.phase;
              e.freq=eq_start.freq;
            }
          }
        }
"""
EXTRA = r"""
      for (auto a : frames[0].used719) std::fprintf(stderr," %d",a);
      for (const auto& branch : frames[0].copy719) {
        if (branch.size()!=256) std::abort();
        for (cd v : branch) std::fprintf(stderr," %.15g %.15g",v.real(),v.imag());
      }
"""
METRICS = """
        events[side]['used']=soft[side][3072:3076]
        events[side]['shadow']=soft[side][3076:]
        assert len(events[side]['shadow'])==1536
"""


def observe(repo, job):
    base = obs.base
    replace = base.replace_once

    def inject(source, old, new):
        if old == '    out.bits.resize(llr.size());':
            anchor = 'struct FrameRec {'
            source = replace(source, anchor, anchor+'\n  std::vector<cd> copy719[3]; int used719[4]={};')
            anchor = '      const Eq eq_start = eq;'
            source = replace(source, anchor, anchor+'\n      Eq shadow[4]={eq,eq,eq,eq};')
            anchor = '        eq.update(u, y, dd, rel);'
            source = replace(source, anchor, STEP+anchor)
        return replace(source, old, new)

    # A control may itself be wrong. Retain payload-truth differences for scoring.
    base.DRIVER = replace(base.DRIVER, "            assert raw==data and e['ok'] and e['clean']",
                          "            assert len(raw)==len(data)\n        events[side]['bad_bits']=bad")
    base.replace_once = inject
    base.COMPARE = replace(base.COMPARE, '1536+256', '1536+256+1540')
    obs.METRICS = replace(obs.METRICS, '[1792:]', '[1792:3072]')+METRICS
    obs.EXTRA += EXTRA
    obs.CASES, obs.LABELS = CASES, LABELS
    obs.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1] == '--last':
        CASES = CASES[-1:]
        del sys.argv[1]
    observe(*(Path(s).resolve() for s in sys.argv[1:]))
