# SPDX-License-Identifier: GPL-3.0-or-later
"""Public Appendix C observer. Keep the output directory outside the checkout."""
from collections import Counter
from pathlib import Path
import json
import math
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PIN = '7277795f3b98a300d80f2be224141048cc38aed0'
BLOBS = {
    'appc_rx.cpp': '82e1d2e28548021901fb1c635e1e4c41491fc228',
    'appc_rx.h': 'ecf92fe421ffd7e8b7b537d229fb92845ff61716',
    'appc_tx.cpp': 'caa8e32c4951bc5523a462551df4639ba1c3a48b',
    'appc_tx.h': 'b20a924a9a7cc6010f1dba97e9f76aa203cfad75',
    'channel.cpp': 'd1eb7ac94fcf353246357b76814ed95b4f35dac2',
    'channel.h': '200e3dd65dde4c8946f2963b2cb51279855f44dc',
    'dsp.cpp': '229f1237aad0abf772336fb815deaed14a26ebc5',
    'dsp.h': '69bcfaef944f0cd6f87c813ebaa11837c1f86b06',
    'fec.cpp': '23a28073c7de23391caefe4f3f52fe0cea4831b9',
    'fec.h': '7d8701879bd51e733ca7a74c71f0668b8985b398',
    'tables.cpp': 'e3a9cefd814cce987a854ad2d0299d1a9488aa7a',
    'tables.h': '70e0b93bf924fbfeae618cdd60d0a40e33039826',
    'wav.cpp': '58fe19cd3aeac8a05bb4c64abb52e34784e9f69f',
    'wav.h': '911765ad623dec38a602c90ae0eb720dd210b497',
    'chanest.h': 'ab0eb8d611af19c75470b587fddc51e60e5453bc',
    'paramchan.h': 'ca4ceca4dd7288079d2e042b66167ef2414ff893',
    'turbo.h': '0a16f712e8c468a82cabce69e71e4e0b8f57c565',
    'chanest.cpp': '1a0081895f08aaec8a86cb1a45226bfbf8f367df',
    'paramchan.cpp': 'ab7f4737587c37e7422c8ebe4fb4223ded5ee5aa',
    'turbo.cpp': 'ab57f6f345264f8bb5a8393d492140a48f33dc01'
}


def require(cond, reason):
    if not cond:
        raise ValueError(reason)


def build(source, out):
    out.mkdir(mode=0o700)
    for name, sha in BLOBS.items():
        path = source/name
        got = subprocess.check_output(['git', 'hash-object', '--no-filters', str(path)], text=True)
        require(got.strip() == sha, 'source mismatch '+name)
        shutil.copyfile(path, out/name)
    receiver = out/'appc_rx.cpp'
    code = receiver.read_text()
    marker = '    bu.clean = ok;'
    require(code.count(marker) == 1, 'instrumentation point')
    receiver.write_text(code.replace(marker, marker+'\n'+(HERE/'position777.inc').read_text()))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread', '-I'+str(out),
                    *sorted(out.glob('*.cpp')), HERE/'position777.cpp', '-o', out/'probe'],
                   check=True, timeout=110)


SEEDS = range(26124500, 26124510)
PAIRS = range(26124510, 26124520)


def continuation(a, b, sync):
    require(all(math.isfinite(x) and 0 <= x <= 1.000001 for x in (a, b, sync)), 'bad fit')
    return min(a, b) >= .55 and sync < .30


def score(seed, log, embedded=False):
    lines = [x.split() for x in log.splitlines() if x.strip()]
    require(seed in SEEDS or seed in PAIRS, 'unknown seed')
    n = 428 + (seed-26124500)%10//2
    truth = (n + 4 + 431)//432
    if embedded:
        require(seed in PAIRS, 'unexpected twin')
        (proof,) = [x for x in lines if x[0] == 'embedded']
        lines.remove(proof)
        length, short, long = map(int, proof[1:])
        require(length == truth*432+40 and short > 0 and long > short, 'invalid continuation')
    require(len(lines) == 5, 'missing or unexpected observations')
    first, last, run, a, b = lines
    tag, sid, size, join, count, cpu, rss = run
    require((tag, int(sid), int(size), int(count)) == ('run', seed, n, 2), 'run identity')
    require(math.isfinite(float(cpu)) and float(cpu) > 0 and int(rss) > 0, 'bad cost')
    require(a[0] == b[0] == 'burst' and 0 <= int(a[1]) < int(join)
            and abs(int(b[1])-int(join)) <= 4, 'start positions')
    require(list(map(int, a[2:])) == [8*n, 1, 1, 1, 0]
            and list(map(int, b[2:])) == [512, 1, 1, 0, 1], 'report missing, unclean or wrong')
    row = dict(seed=seed, size=n, embedded=embedded, join=int(join), cpu=float(cpu), kib=int(rss))
    for offset, obs, name in [(0, first, 'start'), (31, last, 'end')]:
        tag, shift, at, width, block, after, x, y, sync = obs
        require(tag == 'position' and (int(shift), int(at), int(width)) == (offset, 8*n, 3456),
                'wrong marker or geometry')
        require(int(block) == 1+(8*n+offset)//3456 and int(after) > 0, 'observer indexing')
        row[name+'_misplaced'] = int(block) != truth
        row[name+'_veto'] = continuation(float(x), float(y), float(sync))
    if first[4] == last[4]:
        require(first[5:] == last[5:], 'same block, inconsistent observation')
    else:
        require(int(first[5]) < int(last[5]), 'block order')
    return row


def summarize(rows):
    require([r['seed'] for r in rows] == list(SEEDS) and not any(r['embedded'] for r in rows),
            'incomplete panel or duplicate input')
    result = dict(inputs=len(rows), exact_reports=2*len(rows),
                  cpu_s=round(sum(r['cpu'] for r in rows), 6),
                  peak_kib=max(r['kib'] for r in rows))
    for key in ('start_misplaced', 'end_misplaced', 'start_veto', 'end_veto'):
        result[key] = sum(r[key] for r in rows)
    result['paired'] = dict(Counter(str(int(r['start_veto']))+str(int(r['end_veto'])) for r in rows))
    return result


def summarize_pairs(rows):
    expected = [(s, b) for s in PAIRS for b in (False, True)]
    require([(r['seed'], r['embedded']) for r in rows] == expected, 'unmatched panel')
    for true, twin in zip(rows[::2], rows[1::2]):
        require(twin['join'] > true['join'], 'no extra signal')
    result = dict(pairs=len(PAIRS), exact_first=len(PAIRS), clean_prefix=len(PAIRS),
                  exact_following=len(rows), cpu_s=round(sum(r['cpu'] for r in rows), 6),
                  peak_kib=max(r['kib'] for r in rows))
    for arm in ('start', 'end'):
        result[arm+'_false'] = sum(r[arm+'_veto'] for r in rows[::2])
        result[arm+'_missed'] = sum(not r[arm+'_veto'] for r in rows[1::2])
        result[arm+'_misplaced'] = sum(r[arm+'_misplaced'] for r in rows)
    return result


def observe(out, seed, embedded=False):
    log = out/(str(seed)+('-embedded' if embedded else '')+'.log')
    if not log.exists():
        pending = log.with_suffix('.tmp')
        args = [out/'probe', str(seed)] + (['embedded'] if embedded else [])
        with pending.open('xb') as f:
            subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, check=True, timeout=15)
        pending.rename(log)
    return score(seed, log.read_text(), embedded)


def collect(out):
    print(json.dumps(summarize([observe(out, s) for s in SEEDS]), sort_keys=True))


def pairs(out):
    rows = [observe(out, s, twin) for s in PAIRS for twin in (False, True)]
    print(json.dumps(summarize_pairs(rows), sort_keys=True))


if __name__ == '__main__':
    source, output = map(Path, sys.argv[1:])
    build(source, output)
    collect(output)
    pairs(output)
