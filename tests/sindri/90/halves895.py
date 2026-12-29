"""Locate first changed adaptation inputs and decisions in the 890 recording."""
from pathlib import Path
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
    return text.replace(anchor, r"""
        if (m.rate == Rate::R12800 && frames.empty() && s <= 208)
          std::fprintf(stderr, "H895 %d %.17g %.17g %.17g %.17g %d\n",
                       s, y.real(), y.imag(), dd.real(), dd.imag(), int(rel));
""" + anchor)


def run(bundle, exe):
    with local(bundle) as (a, ns):
        orig = ns['run']
        logs = []

        def trace(tool, *args, **kwargs):
            plain = orig(tool, *args, **kwargs)
            if tool != 'observer':
                return plain
            obs = orig(exe, *args, **kwargs)
            lines = obs.stderr.splitlines()
            assert plain.stdout == obs.stdout
            assert plain.stderr.splitlines() == [s for s in lines if not s.startswith((b'T889 ', b'H895 '))]
            updates = [tuple(map(float, s.split()[1:])) for s in lines if s.startswith(b'H895 ')]
            assert [u[0] for u in updates] == list(range(209))
            point, = [s.split() for s in lines if s.startswith(b'T889 ')]
            assert float(point[4]) == 0 or float(point[4])*float(point[5]) > 0
            logs.append((updates, float(point[4])))
            return obs

        ns['run'] = trace
        for seed in (A, B):
            x, y, c = signals(a, ns, seed)
            start = c-1200
            for label, lo, hi in [('base',0,0), ('first',0,240), ('second',240,480), ('both',0,480)]:
                logs.clear()
                pcm = reverse(x, y, start+lo, start+hi)
                assert pcm[c-240:c+240] == y[c-240:c+240]
                sync, _, signed, clean, bad, _, _ = inspect(ns, a, pcm)
                assert sync[-1] == 0 and logs[0] == logs[1]
                rows, unit = logs[0]
                if label == 'base':
                    base = rows
                outputs = [i for i,(r,b) in enumerate(zip(rows,base)) if r[1:3]!=b[1:3]]
                adapting = [i for i in outputs if rows[i][-1] or base[i][-1]]
                decisions = [i for i,(r,b) in enumerate(zip(rows,base)) if r[3:5]!=b[3:5]]
                gates = [i for i,(r,b) in enumerate(zip(rows,base)) if r[-1]!=b[-1]]
                margin = unit*(-1 if a.truth[156] & 16 else 1)
                print(label, 'output/update', outputs[:1], adapting[:1], 'decisions', decisions,
                      'gates', gates, 'margin', margin, signed, clean, bad, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
