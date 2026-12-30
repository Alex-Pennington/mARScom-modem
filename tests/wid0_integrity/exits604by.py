# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe the three affected 604bq seed pairs in temporary builds."""
from unittest.mock import patch

from fresh604bq import Path, sys, kit, replay, cases, SEEDS


def instrument(d):
    f = d/'probe.cpp'
    k = '        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;'
    kit.replace(f, k, r'''
        std::fprintf(stderr, "IDby %d %d %d %d %d %d %d %d %d %d %d %.5f %.5f %.5f %ld %d %d %s|%s\n",
            arm, r.acquired, r.wid.raw, r.wid.waveform, r.wid.interleaver, r.wid.constraint,
            r.wid.checksum_ok, r.wid_votes, r.payload_attempted, r.blocks_decoded, r.end_by_input,
            r.preamble_start_sample, r.data_start_sample, r.end_sample, payload604,
            wid_field(0,kLongInterleaver),r.eom,r.payload_skip_reason.c_str(),r.end_reason.c_str());
''' + k)
    h = d/'m110d/appd_walsh.h'
    k = '        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'
    kit.replace(h, k, r'''
        std::fprintf(stderr,"Blockby %d %ld %d %d %.9f %.6f %d %d\n",
          int(flat604),pos,r.blocks_decoded,int(!pending.empty()),bq,recovery_timing,
          int(weak_block),int(alt_wins));
''' + k)
    k = '        if (weak_block && v != refined) break;'
    kit.replace(h, k, r'''
        std::fprintf(stderr,"Checkby %d %ld %d\n",int(flat604),pos,int(v!=refined));
''' + k)


def build_probe(exe, extra=None):
    copy = kit.shutil.copyfile

    def observed(src, dst, *args, **kwargs):
        result = copy(src, dst, *args, **kwargs)
        if Path(dst).name == 'probe.cpp':
            instrument(Path(dst).parent)
            if extra is not None:
                extra(Path(dst).parent)
        return result

    with patch.object(kit.shutil, 'copyfile', observed):
        kit.build(exe)


def signals(d, probe):
    for seed in (30126411, 30126413, 30126414):
        row = list(dict(cases())[f'low-{SEEDS[seed]}'])
        row[0] = seed
        for level in (-3, 8):
            row[1] = level
            base, _ = replay(d, d/'baseline', row)
            observed, log = replay(d, probe, row)
            assert base == observed
            _, t, arms = base
            if level < 0:
                prior = t
            else:
                assert t == prior
            for arm, native in enumerate(arms):
                lines = [x for x in log if x.startswith(('IDby ', 'Blockby ', 'Checkby '))
                         and int(x.split()[1]) == arm]
                assert sum(x.startswith('IDby ') for x in lines) == 1
                identity = lines[-1].split()
                assert int(identity[2]) == native[0] and int(identity[10]) == native[4]
                assert int(identity[17]) == native[2]
                yield seed, level, arm, t, native, lines, log


def report(d):
    exe = d/'exits604by'
    build_probe(exe)
    for seed, level, arm, t, native, lines, _ in signals(d, exe):
        print(seed, level, arm, len(t)*4, native[:5], flush=True)
        print(*lines, sep='\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
