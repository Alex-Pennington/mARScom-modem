"""Trace the selected 12800US symbol without editing the checkout or bundle."""
from hashlib import sha256
import math
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from cross885 import A, B
from noise774 import local
from reverse888 import inspect, reverse
from window887 import signals

PIN = '8441166b4dd64f29d19ceba52734959649945981'
TRACE = r"""
      if (m.rate == Rate::R12800 && f0 == 0 && f == 0 && variant == 0 && s == 208) {
        float unit[6];
        symbol_llrs(m.rate, fr.y[s], scr[s], 1., unit);
        std::fprintf(stderr,"T889 %.17g %.17g %.17g %.9g %.9g %zu\n",
                     fr.y[s].real(), fr.y[s].imag(), fr.sigma2,
                     double(unit[4]), double(o[4]), fr.s2.size());
      }
"""


def build(tmp, observe, instrument=None):
    assert sha256(observe.read_bytes()).hexdigest() == (
        '2d36c53e98120599fbdfd955ceddf449a05914f156afd41c2985e5d98142dc8f')
    with subprocess.Popen(['git', 'archive', PIN, 'third_party/m110b-appc'],
                          stdout=subprocess.PIPE) as git:
        with tarfile.open(fileobj=git.stdout, mode='r|') as archive:
            archive.extractall(tmp, filter='data')
        assert git.wait() == 0
    cwd = tmp/'third_party/m110b-appc'
    subprocess.run([sys.executable, '-I', observe], cwd=cwd, check=True)
    path = cwd/'src/observer.cpp'
    text = path.read_text()
    anchor = '      symbol_llrs(m.rate, fr.y[s], scr[s], fr.s2.empty() ? fr.sigma2 : double(fr.s2[size_t(s)]), o);'
    assert text.count(anchor) == 1
    if instrument is not None:
        text = instrument(text)
    path.write_text(text.replace(anchor, anchor+TRACE))
    units = 'appc_tx dsp fec turbo chanest paramchan tables wav channel observer'.split()
    exe = tmp/'trace'
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                    '-I.', '-Isrc', '-D_USE_MATH_DEFINES', 'tools/appc_rx.cpp',
                    *['src/'+x+'.cpp' for x in units], '-o', exe], cwd=cwd, check=True)
    return exe


def run(bundle, exe):
    with local(bundle) as (a, ns):
        run_tool = ns['run']
        traces = []

        def trace(tool, *args, **kwargs):
            if tool != 'observer':
                return run_tool(tool, *args, **kwargs)
            orig = run_tool(tool, *args, **kwargs)
            obs = run_tool(exe, *args, **kwargs)
            assert orig.stdout == obs.stdout
            assert orig.stderr.splitlines() == [s for s in obs.stderr.splitlines()
                                                 if not s.startswith(b'T889 ')]
            line, = [s for s in obs.stderr.splitlines() if s.startswith(b'T889 ')]
            traces.append(tuple(map(float, line.split()[1:])))
            return obs  # gate884 checks both traced payloads against stock

        ns['run'] = trace
        for seed in (A, B):
            x, y, center = signals(a, ns, seed)
            for shift in (None, -960, 0, 960):
                pcm = y if shift is None else reverse(x, y, center+shift-240, center+shift+240)
                traces.clear()
                sync, snr, signed, clean, bad, _, _ = inspect(ns, a, pcm)
                assert sync[-1] == 0 and len(traces) == 2 and traces[0] == traces[1]
                re, im, var, unit, llr, override = traces[0]
                sign = -1 if a.truth[156] & 16 else 1
                assert override == 0 and llr*sign == signed
                assert abs(max(-50, min(50, unit/max(var, .0001)))-llr) < .00001
                assert abs(-10*math.log10(var)-snr[0]) <= .0051
                print(shift, re, im, var, unit*sign, signed, clean, bad)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve()))
