"""Is the 4415 co-channel loss set by where the interferer's scrambler falls against ours?

For each seed, moves the second signal's entry (m75_ber --co-skip) so that its data scrambler
(160 symbols at 2400 Bd, 66.67 ms) sits at a chosen lag from the wanted signal's, and counts bit
errors. Lag 0 is ALIGN_S, read from the lost messages of the run of 2026-12-26.

Usage: python3 -I align_4415.py M75_BER
"""
import concurrent.futures as cf
import os
import re
import subprocess
import sys

PERIOD = 160 / 2400
ALIGN_S = -0.0058  # (data_start / 48000 + co_skip - 4.8) mod PERIOD at the losses
LAGS_MS = [-6, -3, -1.5, -0.75, -0.4, -0.2, 0, 0.2, 0.4, 0.75, 1.5, 3, 6, 20]
SEEDS = list(range(10001, 10021)) + [10311, 10830, 10940]  # 20 that decoded, 3 that did not


def ber(tool, seed, extra):
    p = subprocess.run([tool, '--mode', '75L', '--bytes', '450', '--snr', '10', '--cochannel', '-6',
                        '-v', '--seeds', str(seed), *extra], capture_output=True, text=True, timeout=1800)
    if p.returncode:
        sys.exit(f'm75_ber seed {seed} {extra}: {p.stderr[-2000:]}')
    skip = float(re.search(r'entered ([\d.]+) s', p.stderr)[1])
    start = int(re.search(r'data_start=(\d+)', p.stderr)[1])
    return skip, start / 48000, int(re.search(r' err=(\d+) ', p.stdout)[1])


def lag_ms(skip, start):
    d = (start + skip - 4.8 - ALIGN_S) % PERIOD
    return 1000 * (d if d < PERIOD / 2 else d - PERIOD)


def seed_row(tool, seed):
    skip, start, err = ber(tool, seed, [])
    errors = []
    for want in LAGS_MS:
        s = skip + (want - lag_ms(skip, start)) / 1000
        if s < 4.8:
            s += PERIOD
        _, got_start, e = ber(tool, seed, ['--co-skip', f'{s:.6f}'])
        if abs(got_start - start) > 0.001:
            print(f'seed {seed} lag {want}: the wanted data start moved')
        errors.append(e)
    return seed, lag_ms(skip, start), err, errors


def main():
    tool = sys.argv[1]
    print('bit errors of 3600 by scrambler lag (ms)')
    print('seed   own_lag own_err ' + ' '.join(f'{v:>5}' for v in LAGS_MS))
    lost = [0] * len(LAGS_MS)
    with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
        for seed, lag, err, errors in ex.map(lambda s: seed_row(tool, s), SEEDS):
            print(f'{seed}  {lag:+7.2f} {err:>7} ' + ' '.join(f'{e:>5}' for e in errors), flush=True)
            lost = [n + (e > 0) for n, e in zip(lost, errors)]
    print(f'messages lost of {len(SEEDS)}: ' + ' '.join(f'{v}ms:{n}' for v, n in zip(LAGS_MS, lost)))


if __name__ == '__main__':
    main()
