# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycle 2. Test the predeclared disagreement flag without changing a delivery."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import common608 as base
from final605 import checked, collect, trial
from order523 import change


def cases():
    for seed, mode, order in base.cases():
        yield [seed+100, mode, order]


def fixture(src):
    return base.fixture(src).replace('edit608', 'flag608')


def receiver(src):
    # Keep exactly the original window, uniqueness and stock endpoint checks.
    # Remove the entire substitution branch, including its EOM rescan.
    apply = base.APPLY
    start = apply.index('            if(arm608 && chosen->near')
    end = apply.index('\n        }\n    }', start)
    observe = apply[:start] + """            if(arm608) {
                if(chosen->near.size()!=40 || chosen->far.size()!=40) std::abort();
                same608 = chosen->near==chosen->far;
                different608 = same608 && chosen->near!=chosen->stock;
                flag608 = !same608;
            }""" + apply[end:]
    return change(base.receiver(src), apply, observe)


def build(src, dest):
    base.compile_pair(src, dest, (fixture, base.dip, receiver))


def decode(exe, case, directory):
    return collect(exe, case, directory, delay=0.5 if case[0] < 26123608 else 2)


def evaluate(row):
    case, digest, truth, (stock, candidate) = row
    counts, got, (eligible, same, different, flag) = candidate
    checked(flag in (0, 1) and flag == eligible-same, 'flag mismatch')
    checked(stock[1] == got, 'changed output')
    # Reuse all cycle 1 acquisition, endpoint, payload and eligibility checks.
    observation = [counts, got, [eligible, same, different, 0]]
    pair, c = base.evaluate([case, digest, truth, [stock, observation]])
    checked(pair[0] == pair[1], 'transition')
    c.update(flags=flag, flagged_wrong=flag*(pair=='WW'),
             flagged_exact=flag*(pair=='EE'), safe_exact=(eligible-flag)*(pair=='EE'))
    return pair, c


def decision(pairs, counts):
    s = counts['signal']
    checked(sum(pairs['signal'].values()) == 36 and sum(pairs['null'].values()) == 4,
            'incomplete pilot')
    if pairs['null']['MM'] != 4 or pairs['clean']['EE'] != 4:
        return 'reject control failure'
    if s['flagged_exact']:
        return 'reject flagged exact'
    if not s['flagged_wrong'] or not s['safe_exact']:
        return 'park insufficient exposure'
    return 'shadow criterion met'


def report(dest):
    pairs, counts = defaultdict(Counter), defaultdict(Counter)
    hashes, messages = set(), {}
    for index, case in enumerate(cases()):
        row = json.loads((dest/f'{index:02d}.json').read_text())
        args, digest, truth, arms = row
        seed, mode, _ = case
        checked(args == case and len(bytes.fromhex(digest)) == 32 and digest not in hashes,
                'case or waveform')
        hashes.add(digest)
        checked(messages.setdefault(seed, truth) == truth, 'unpaired payload')
        pair, c = evaluate(row)
        if c['eligible'] or 'W' in pair:
            print('event', seed, mode, pair, arms[1][2])
        for key in ([mode, 'all', 'signal'] if mode != 'null' else [mode, 'all']):
            pairs[key][pair] += 1
            counts[key].update(c)
    checked(len(hashes) == 40 and len(messages) == 16, 'coverage')
    for key in pairs:
        print(key, dict(pairs[key]), dict(counts[key]))
    print(decision(pairs, counts))
    return pairs, counts


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('shadow608.py order523 new-private-output')
    src, out = map(Path, sys.argv[1:])
    build(src, out)
    trial(out/'probe', out/'results', cases, decode)
    report(out/'results')
