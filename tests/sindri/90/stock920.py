"""Observe the padded playback decoder input without changing any metrics."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from play903 import sources, decode
from prefix918 import trace


def build(root,d):
    src = root/'third_party/m110-modem'
    for sub in ('src','api','m110a_rx'):
        shutil.copytree(src/sub, d/sub)
    path = d/'src/modem/m110a_codec.h'
    code = path.read_text()
    first = 'demap_frames(all_symbols, 0, all_symbols.size() / pattern_len, phase_offset, opts, soft_bits);'
    last = 'viterbi.decode_block(soft_for_viterbi, decoded_bits, true);'
    assert code.count(first) == code.count(last) == 1
    log = r"""
        std::fprintf(stderr,"F920 %.9g %zu\n",opts.snr_db,all_symbols.size());
"""
    capture = r"""
            std::fprintf(stderr,"S920");
            for (auto v : soft_for_viterbi) std::fprintf(stderr," %d",int(v));
            std::fprintf(stderr,"\n");
"""
    path.write_text('#include <cstdio>\n'+code.replace(first,first+log).replace(last,capture+last))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],
                   cwd=d, check=True, timeout=240)
    return exe


def run(root,d,cache=None):
    exe = build(root,d)
    for kind, truth, iq in sources(root,d):
        f, raw, errors, log = decode(exe,d,iq+bytes(3*96000*8),truth)
        events = [s.split() for s in log.splitlines() if s.startswith(('F920 ','S920 '))]
        assert [s[0] for s in events] == ['F920','S920']*2
        assert [int(s[-1]) for s in events[::2]] == [44159,35280]
        assert errors == ([658,660] if kind == 'noise' else [])
        assert (f['start_s'],f['end_s'],f['quality_db']) == ('0.505','15.805','35.9')
        snr, minimum, estimate = ('13.0','0.8',8.56093502) if kind == 'noise' else ('16.8','40.0',9.65988541)
        assert (f['snr_db'],f['block_quality_min_db']) == (snr,minimum)
        assert abs(float(events[2][1])-estimate) < 1e-5
        v = list(map(int,events[-1][1:]))
        bits = [(b>>j)&1 for b in truth for j in range(8)]
        bad, history = trace(bits,v)
        assert bad == errors
        print(kind,len(v),bad,history,flush=True)
        if cache is not None:
            with (cache/kind).open('xb') as fp:
                fp.write(truth+bytes(x & 255 for x in v))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),
            Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None)
