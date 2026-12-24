# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace a fresh independent missed trigger and a harmful agreement.
Private paired replays only. Bypass one entry gate solely on the known bad block."""
from pathlib import Path
import shutil
import os
import subprocess
from replay527 import trials, run, root, baseline, change, read
from admit527 import inspect
from audit525 import audit

work = Path('entry527')


def build():
    work.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(root/folder, work/folder)
    shutil.copyfile(root/'bench.cpp', work/'bench.cpp')
    h = work/'m110d/appd_walsh.h'
    code = change(h.read_text(), '                alt_wins = aa > an;', r'''
                if((pos-in.start_sym)/(nsym*kWalshLen)==std::stoi(std::getenv("INDEX527")))
                    std::fprintf(stderr,"boundary %.8f %.8f\n",aa,an);
                alt_wins = aa > an;''')
    key = '        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {'
    h.write_text(change(code, key, r'''
        bool target527=(pos-in.start_sym)/(nsym*kWalshLen)-1==std::stoi(std::getenv("INDEX527"));
        int force527=target527?std::stoi(std::getenv("FORCE527")):0;
        if(target527){
            int diff=0;
            for(int i=0;i<40;i++)diff+=v[i]!=refined[i];
            std::fprintf(stderr,"quality %.9f alt %d delay %d pass_diff %d\n",bq,alt_wins,in.path_delay(),diff);
        }
        if (!weak_block && (bq < 0.32 || (force527&1)) && ip->input_bits == 40 &&
            (alt_wins || (force527&2))) {'''))
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{work}', '-DM110D_WALSH_FING_THR=2.0', work/'bench.cpp',
                    '-o', work/'probe'], check=True)


def trace(t, order, seed, noise, index, expected):
    path = work/str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), OUT525=str(root/str(seed)),
                      SHIFT524='0', INDEX527=str(index), FORCE527='0')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
    assert digest.startswith(expected)
    def replay(mode, arms):
        os.environ['FORCE527'] = str(mode)
        d, (_, ref, rows), logs = run([*t[:-1], arms], order, path, True, work/'probe')
        assert ref == truth and d == digest
        errors = [((int(row[-1], 16)^int(truth, 16)).bit_count() if
                  row[2:4] == stock[2:4] and len(row[-1]) == len(truth) else None) for row in rows]
        print(seed, mode, arms, 'calls', [r[5] for r in rows], 'errors', errors, logs[:2], flush=True)
        return rows[0]
    assert replay(0, '0') == stock
    if not stock[5]:
        assert index == 7
        for mode in (1, 2):
            replay(mode, '0')
        replay(3, '023')
    else:
        replay(0, '023')
    path.unlink()
    if (root/f'{seed}.{index}.3').exists():
        audit(read(seed, index))
        inspect(seed, index)


if __name__ == '__main__':
    if not (work/'probe').exists():
        build()
    jobs = list(trials('fresh'))
    trace(*jobs[8], 7, '7a7e407847301afc')
    trace(*jobs[6], 1, '0a1c5775c815ecf0')
