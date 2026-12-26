"""The two open STANAG 4415 interference conditions, measured with m75_ber over fixed seeds.

docs/m110a-75bps.md, "STANAG 4415", gives the sources of each figure. None is from the STANAG text.

  run    --ber M75_BER --shard I --shards N --out FILE   one shard's per-message records
  report --records FILE... --records-out F --summary F   totals, bounds and verdicts

Each case is 75L with 450-byte messages at +10 dB SNR (3 kHz) on an unfaded path. A message that
is not exact is received again with -v (the receiver's log line) and with --no-excise, and both
results are kept in its record, to place the failure.

Verdict against BER < 1e-4, fixed before the run:
  not met    the measured BER is 1e-4 or more
  met        both 95% upper bounds are under 1e-4: Clopper-Pearson over bits (independent bits),
             and a bootstrap over whole messages (errors cluster within a message)
  not shown  otherwise
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

LIMIT = 1e-4
FIRST_SEED = 10001  # held out: no receiver constant was chosen on a seed from here up
# name -> (messages, m75_ber interference arguments)
CASES = {
    'cochannel_sir_m6': (2000, ['--cochannel', '-6']),   # interferer 6 dB stronger than wanted
    'cochannel_sir_p6': (1000, ['--cochannel', '6']),    # interferer 6 dB weaker than wanted
    'voice_sir_m25': (2000, ['--voice', '-25']),         # synthetic speech-like, 25 dB stronger
    'no_interferer': (200, []),                          # control
}
COMMON = ['--mode', '75L', '--bytes', '450', '--snr', '10']
CHUNK = 5
KV = re.compile(r'(\w+)=("[^"]*"|\S+)')
INTS = ('seed', 'bits', 'err', 'success', 'eom', 'exact', 'sync')


def ber(tool, extra, s0, s1):
    p = subprocess.run([tool] + COMMON + extra + ['--seeds', f'{s0}:{s1}'],
                       capture_output=True, text=True, timeout=3600)
    if p.returncode != 0:
        raise RuntimeError(f'm75_ber {extra} seeds {s0}:{s1} exit {p.returncode}: {p.stderr[-2000:]}')
    rows = []
    for line in p.stdout.splitlines():
        if line.startswith('seed='):
            row = {k: v.strip('"') for k, v in KV.findall(line)}
            for k in INTS:
                row[k] = int(row[k])
            rows.append(row)
    if [r['seed'] for r in rows] != list(range(s0, s1 + 1)):
        raise RuntimeError(f'm75_ber {extra} seeds {s0}:{s1}: missing seed lines')
    return rows, p.stderr


def chunk(tool, case, s0, s1):
    extra = CASES[case][1]
    rows, _ = ber(tool, extra, s0, s1)
    for r in rows:
        r['case'] = case
        if r['err'] or not r['exact']:
            s = r['seed']
            _, log = ber(tool, extra + ['-v'], s, s)
            r['rx_log'] = [ln for ln in log.splitlines() if ln.startswith(('[RX M75]', 'co-channel'))]
            again, _ = ber(tool, extra + ['--no-excise'], s, s)
            r['no_excise'] = {k: again[0][k] for k in ('err', 'success', 'eom', 'sync', 'quality_db')}
    return rows


def run(a):
    work = []
    for case, (n, _) in CASES.items():
        seeds = range(FIRST_SEED, FIRST_SEED + n)
        for i in range(0, n, CHUNK):
            if (i // CHUNK) % a.shards == a.shard:
                part = seeds[i:i + CHUNK]
                work.append((case, part[0], part[-1]))
    done = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'w') as out:
        for f in cf.as_completed([ex.submit(chunk, a.ber, *w) for w in work]):
            for r in f.result():
                out.write(json.dumps(r, sort_keys=True) + '\n')
            out.flush()
            done += 1
            print(f'{done}/{len(work)} chunks', flush=True)


def summarise(rows):
    import numpy as np
    from scipy.stats import beta

    def upper(k, n):  # two-sided 95% Clopper-Pearson upper end
        return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))

    n = len(rows)
    errs = np.array([r['err'] for r in rows], dtype=np.int64)
    size = rows[0]['bits']
    bits, err = n * size, int(errs.sum())
    bad = int((errs > 0).sum())
    # Resample whole messages. Messages share one size, so a resample's errored-message count is
    # binomial and its errors are drawn from the errored messages.
    boot = 0.0
    if bad:
        rng = np.random.default_rng(4415)
        nz = errs[errs > 0]
        counts = rng.binomial(n, bad / n, 20000)
        boot = float(np.quantile([rng.choice(nz, c).sum() / bits for c in counts], 0.975))
    s = dict(messages=n, bits=bits, bit_errors=err, ber=err / bits,
             ber_upper95_bits=upper(err, bits), ber_upper95_messages=boot,
             messages_with_errors=bad, message_error_rate_upper95=upper(bad, n),
             exact=sum(r['exact'] for r in rows), sync=sum(r['sync'] for r in rows),
             false_success=sum(1 for r in rows if r['success'] and r['err']),
             seeds=[rows[0]['seed'], rows[-1]['seed']])
    if s['ber'] >= LIMIT:
        s['verdict'] = 'not met'
    elif max(s['ber_upper95_bits'], s['ber_upper95_messages']) < LIMIT:
        s['verdict'] = 'met'
    else:
        s['verdict'] = 'not shown'
    return s


def report(a):
    rows = []
    for path in a.records:
        with open(path) as f:
            rows += [json.loads(line) for line in f]
    rows.sort(key=lambda r: (r['case'], r['seed']))
    summary = dict(limit_ber=LIMIT, args=COMMON, commit=os.environ.get('GITHUB_SHA', ''),
                   run=os.environ.get('GITHUB_RUN_ID', ''), cases={})
    for case, (n, extra) in CASES.items():
        got = [r for r in rows if r['case'] == case]
        if [r['seed'] for r in got] != list(range(FIRST_SEED, FIRST_SEED + n)):
            sys.exit(f'{case}: {len(got)} records, want seeds {FIRST_SEED}..{FIRST_SEED + n - 1}')
        s = summarise(got)
        s['interference'] = extra
        summary['cases'][case] = s
        print(case, json.dumps(s))
    with open(a.records_out, 'w') as f:
        f.writelines(json.dumps(r, sort_keys=True) + '\n' for r in rows)
    with open(a.summary, 'w') as f:
        json.dump(summary, f, indent=1, sort_keys=True)
        f.write('\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--ber', required=True)
    r.add_argument('--shard', type=int, required=True)
    r.add_argument('--shards', type=int, required=True)
    r.add_argument('--jobs', type=int, default=os.cpu_count())
    r.add_argument('--out', required=True)
    r.set_defaults(f=run)
    p = sub.add_parser('report')
    p.add_argument('--records', nargs='+', required=True)
    p.add_argument('--records-out', required=True)
    p.add_argument('--summary', required=True)
    p.set_defaults(f=report)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
