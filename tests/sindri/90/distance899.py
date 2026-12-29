"""Measure native adaptation distances without changing any receiver decisions."""
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from noise774 import local
from paths886 import scale_channel
from reverse888 import inspect
from symbol889 import build


def instrument(text):
    anchor = '        eq.update(u, y, dd, rel);'
    assert text.count(anchor) == 1
    return text.replace(anchor, r"""
        if (m.rate == Rate::R12800 && frames.empty() && s <= 208)
          std::fprintf(stderr, "D899 %d %.17g %d %d\n", s,
                       std::sqrt(std::norm(y-dd)/dd_gate2), int(dd_frozen), int(rel));
""" + anchor)


def observer(ns, exe):
    orig = ns['run']
    traces = []

    def trace(tool, *args, **kwargs):
        plain = orig(tool, *args, **kwargs)
        if tool != 'observer':
            return plain
        obs = orig(exe, *args, **kwargs)
        lines = obs.stderr.splitlines()
        assert plain.stdout == obs.stdout
        assert plain.stderr.splitlines() == [s for s in lines if not s.startswith((b'T889 ', b'D899 '))]
        rows = [s.split()[1:] for s in lines if s.startswith(b'D899 ')]
        assert [int(r[0]) for r in rows] == list(range(209))
        values = [(float(d), int(f), int(v)) for _,d,f,v in rows]
        assert all(v == (not f and d < 1) for d,f,v in values)
        traces.append(values)
        return obs

    ns['run'] = trace

    def observe(a, pcm):
        traces.clear()
        obs = inspect(ns, a, pcm)
        assert len(traces)==2 and traces[0] == traces[1] and obs[0][-1] == 0
        return obs, traces[0]

    return observe


def run(bundle, exe):
    with local(bundle) as (a, ns):
        observe = observer(ns, exe)
        for a.seed in (7700114, 8860101):
            a.truth = Random(a.seed).randbytes(240)
            x = ns['render'](a.truth)
            for sigma in (855, 810):
                channel = scale_channel(ns, sigma)
                for arm in ns['arms']:
                    obs, trace = observe(a, channel(x, arm))
                    assert not any(f for _,f,_ in trace)
                    pair = [trace[i] for i in (186,196)]
                    print(a.seed, sigma, arm, *(round(d,6) for d,_,_ in pair),
                          ''.join(str(v) for _,_,v in pair), *obs[2:], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
