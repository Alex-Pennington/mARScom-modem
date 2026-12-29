"""Counterfactual replay of recorded adaptation flags in a temporary diagnostic."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cross885 import A, B
from noise774 import local
from reverse888 import inspect, reverse
from symbol889 import build
from window887 import signals


def instrument(text):
    anchor = '        eq.update(u, y, dd, rel);'
    assert text.count(anchor) == 1
    return '#include <cstdlib>\n' + text.replace(anchor, r"""
        if (m.rate == Rate::R12800 && frames.empty() && s < 208) {
          const char *flags = std::getenv("REPLAY896");
          if (flags && *flags) {
            if (std::string(flags).size() != 208) std::abort();
            rel = flags[s] == '1';
          }
          std::fprintf(stderr, "F896 %d %d\n", s, int(rel));
        }
""" + anchor)


def run(bundle, exe, intervention=None):
    with local(bundle) as (a, ns):
        orig = ns['run']
        logs = []
        mode = None

        def trace(tool, *args, feed=b''):
            if tool not in ('appc_rx', 'observer') or mode is None:
                return orig(tool, *args, feed=feed)
            obs = subprocess.run([exe, *args], input=feed, capture_output=True,
                                 env=dict(os.environ, REPLAY896=mode), check=True, timeout=90)
            pairs = [s.split()[1:] for s in obs.stderr.splitlines() if s.startswith(b'F896 ')]
            assert [int(i) for i,_ in pairs] == list(range(208))
            logs.append(''.join(v.decode() for _,v in pairs))
            return obs

        def replay(pcm, schedule):
            nonlocal mode
            mode = schedule
            logs.clear()
            obs = inspect(ns, a, pcm)
            if schedule is None:
                return obs, None
            assert len(logs) == 4 and len(set(logs)) == 1
            assert not schedule or logs[0] == schedule
            return obs, logs[0]

        ns['run'] = trace
        for seed in (A, B):
            x, y, c = signals(a, ns, seed)
            waves = [y, reverse(x, y, c-1200, c-960)]
            native = []
            for pcm in waves:
                stock, _ = replay(pcm, None)
                direct, flags = replay(pcm, '')
                assert stock == direct and set(flags) <= {'0','1'}
                assert replay(pcm, flags)[0] == stock
                native.append((stock, flags))
            print('differing flags', [j for j,(a0,a1) in enumerate(zip(native[0][1],native[1][1]))
                                      if a0 != a1])
            if intervention is not None:
                intervention(waves, native, replay)
                continue
            for i, pcm in enumerate(waves):
                swapped, _ = replay(pcm, native[1-i][1])
                base = native[i][0]
                print(i, 'native', base, 'swap', swapped, 'added', sorted(set(swapped[4])-set(base[4])))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
