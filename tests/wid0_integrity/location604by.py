# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace accepted count sequence and the two isolated weak-block exits."""
from exits604by import build_probe, signals, sys, Path, kit
from truth603q import pack


def extend(d):
    f = d/'probe.cpp'
    k = '        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;'
    kit.replace(f, k, r'''
        std::fprintf(stderr,"Lockby %d %s %.6f %.6f %.6f %d",arm,
          r.preamble_shape.c_str(),r.acq_metric,r.acq_time,r.freq_offset_hz,
          int(r.count_parity_ok));
        for(auto count:r.counts) std::fprintf(stderr," %d",count);
        std::fputc('\n',stderr);
''' + k)
    f = d/'m110d/appd_walsh.h'
    k = '        if (weak_block && v != refined) break;'
    kit.replace(f, k, r'''
        if(ip->input_bits==40){
            std::fprintf(stderr,"Wordby %d %d",int(flat604),r.blocks_decoded);
            for(const auto &word:{v,refined}){
                unsigned long long value=0;
                for(int i=0;i<40;i++) value|=uint64_t(word[i])<<i;
                std::fprintf(stderr," %llu",value);
            }
            std::fputc('\n',stderr);
        }
''' + k)


def report(d):
    exe = d/'location604by'
    build_probe(exe, extend)
    for seed, level, arm, t, native, lines, log in signals(d, exe):
        lock, = [x for x in log if x.startswith(f'Lockby {arm} ')]
        print(seed, level, lock)
        if native[1] and not native[2]:
            j = native[4]
            words = [x.split() for x in log if x.startswith(f'Wordby {arm} ')]
            assert len(words) == j+1 and int(words[-1][2]) == j
            assert lines[-3].split()[7] == '1' and lines[-2].split()[-1] == '1'
            assert j*10 == len(native[-1]) and (j+1)*10 <= len(t)
            prefix = (int(native[-1], 16)^int(t[:j*10], 16)).bit_count()
            print('prefix errors', prefix, 'stop', j, 'first and refined errors',
                  [(int(x)^int(pack(t, j))).bit_count() for x in words[-1][3:]], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
