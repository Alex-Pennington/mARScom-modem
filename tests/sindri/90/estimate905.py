"""Cross only the playback probe estimate on the selected 903 loss and control."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from play903 import sources, decode


def build(root, d):
    src = root/'third_party/m110-modem'
    source = (src/'api/modem_rx.cpp').read_text()
    line = 'snr_db = codec.estimate_snr_from_probes(syms);'
    assert source.count(line) == 1
    trace = r"""
                    float original905 = snr_db;
                    if (const char* value905 = std::getenv("SWAP905")) {
                        if (syms.size() == 36959 || syms.size() == 35280)
                            snr_db = std::stof(value905);
                    }
                    std::fprintf(stderr, "E905 %zu %.9g %.9g\n", syms.size(),
                                 original905, snr_db);
"""
    (d/'trace.cpp').write_text('#include <cstdio>\n#include <cstdlib>\n#include <string>\n'
                               +source.replace(line, line+trace))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc','-Iapi',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    d/'trace.cpp','modem_tx.o','-o',exe], cwd=src, check=True, timeout=180)
    return exe


def run(root, d):
    exe = build(root, d)
    for kind, truth, iq in sources(root, d):
        def measure(tail, force=None):
            env = os.environ.copy()
            env.pop('SWAP905', None)
            if force is not None:
                env['SWAP905'] = force
            fields, raw, errors, log = decode(exe, d, iq+bytes(tail*3*96000*8), truth, env=env)
            events = [s.split()[1:] for s in log.splitlines() if s.startswith('E905 ')]
            print(kind, tail, events, errors, flush=True)
            size = ('36959','35280')[tail]
            (old, used), = [(a,b) for n,a,b in events if n == size]
            assert used == (old if force is None else force)
            assert all(a == b for n,a,b in events if n != size)
            return fields, raw, old, errors

        baseline = [measure(t) for t in (0,1)]
        for t, (f, raw, old, bad) in enumerate(baseline):
            assert bad == ([658,660] if kind == 'noise' and t else [])
            assert (f['start_s'], f['end_s']) == ('0.505', ('16.505','15.805')[t])
            assert f['quality_db'] == '35.9'
            assert f['block_quality_min_db'] == ('0.8' if kind == 'noise' else '40.0')
            assert f['snr_db'] == (('10.0','13.0') if kind == 'noise' else ('11.6','16.8'))[t]
            _, opposite, other, _ = baseline[1-t]
            g, result, measured, _ = measure(t, other)
            assert measured == old and g == f
            print('opposite bytes', result == opposite, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
