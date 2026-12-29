"""Replay one equalizer dot product with one component swapped at a time."""
import cmath
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cross885 import A, B
from noise774 import local
from reverse888 import inspect, reverse
from symbol889 import build
from window887 import signals


def instrument(text):
    anchor = '        fr.y[s] = y;'
    assert text.count(anchor) == 1
    marker = '      symbol_llrs(m.rate, fr.y[s], scr[s], fr.s2.empty() ? fr.sigma2 : double(fr.s2[size_t(s)]), o);'
    assert text.count(marker) == 1
    text = text.replace(marker, r"""
      if (m.rate == Rate::R12800 && f0 == 0 && f == 0 && variant == 0 && s == 208) {
        std::fprintf(stderr, "M890");
        for (int v = 0; v < 64; ++v) {
          auto p = map_symbol(m.rate, v, scr[s]);
          std::fprintf(stderr, " %.17g %.17g", double(p.real()), double(p.imag()));
        }
        std::fprintf(stderr, "\n");
      }
""" + marker)
    return text.replace(anchor, anchor + r"""
        if (m.rate == Rate::R12800 && s == 208 && frames.empty()) {
          std::fprintf(stderr, "T890 %d %d %.17g", eq.nf, eq.nb, eq.phase);
          for (const auto &arr : {u, eq.w})
            for (auto v : arr) std::fprintf(stderr, " %.17g %.17g", v.real(), v.imag());
          std::fprintf(stderr, "\n");
        }
""")


def replay(state):
    samples, phase, feed, back, past = state
    u = [s*cmath.exp(-1j*phase) for s in samples] + past
    return sum(w.conjugate()*v for w, v in zip(feed+back, u, strict=True))


def decode(lines):
    def fields(tag):
        line, = [s for s in lines if s.startswith(tag)]
        return list(map(float, line.split()[1:]))
    re, im, *_ = fields(b'T889 ')
    nf, nb, phase, *pairs = fields(b'T890 ')
    k, n = int(nf), int(nf+nb)
    assert len(pairs) == 4*n
    both = [complex(r, i) for r, i in zip(pairs[::2], pairs[1::2])]
    state = [[v*cmath.exp(1j*phase) for v in both[:k]], phase,
             both[n:n+k], both[n+k:], both[k:n]]
    assert abs(replay(state)-complex(re, im)) < 1e-12
    coords = fields(b'M890 ')
    assert len(coords) == 128
    points = [complex(r, i) for r, i in zip(coords[::2], coords[1::2])]
    assert abs(margin(points, replay(state))-fields(b'T889 ')[3]) < 1e-6
    return state, points


def margin(points, y):
    costs = [min(abs(y-p)**2 for v, p in enumerate(points) if (v & 2) == bit)
             for bit in (0, 2)]
    return costs[1]-costs[0]


def run(bundle, exe):
    with local(bundle) as (a, ns):
        orig = ns['run']
        traces = []

        def trace(tool, *args, **kwargs):
            result = orig(tool, *args, **kwargs)
            if tool != 'observer':
                return result
            obs = orig(exe, *args, **kwargs)
            lines = obs.stderr.splitlines()
            assert result.stdout == obs.stdout
            assert result.stderr.splitlines() == [s for s in lines if not s.startswith((b'T889 ', b'T890 ', b'M890 '))]
            traces.append(decode(lines))
            return obs

        ns['run'] = trace
        for seed in (A, B):
            x, y, c = signals(a, ns, seed)
            traces.clear()
            for pcm in (y, reverse(x, y, c-1200, c-720)):
                print(inspect(ns, a, pcm))
            assert all(t[1] == traces[0][1] for t in traces)
            points = traces[0][1]
            sign = -1 if a.truth[156] & 16 else 1
            base, same, other, again = [t[0] for t in traces]
            assert base == same and other == again
            print('sample delta', max(abs(u-v) for u,v in zip(base[0], other[0])),
                  'same decisions', base[4] == other[4])
            for i, name in enumerate(('samples', 'phase', 'feed', 'back', 'past')):
                swaps = []
                for src, donor in ((base, other), (other, base)):
                    trial = src.copy()
                    trial[i] = donor[i]
                    swaps.append(sign*margin(points, replay(trial)))
                print(name, *swaps)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
