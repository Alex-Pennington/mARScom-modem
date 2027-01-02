# SPDX-License-Identifier: GPL-3.0-or-later
"""CW68. Apply the frozen no-end retry only to verified 4 dB receipts."""
from array import array
from collections import Counter
from hashlib import sha256
from copy import deepcopy
import json
from pathlib import Path
import sys
import time

import numpy as np
from cw01_stock import ROOT, check
from cw02 import digest
import cw49
import cw59
import cw61
import cw62
import cw66_reader
from cw66_transfer import eligible
import cw68_shallow as source
import cw66_intervention as test


def key(reader, build, binary):
    check(cw66_reader.render((build/'main.cpp').read_text()) ==
          (reader/'main.cpp').read_text(), 'different receiver')
    return ' '.join((test.key(reader), digest(Path(__file__).with_name('cw66_transfer.py')),
                     source.key(build, binary), digest(Path(__file__))))


def run(root, out, reader, build, binary, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, out, reader, build, binary))
          and not out.is_relative_to(root) and not root.is_relative_to(out), 'external')
    tag = key(reader, build, binary)
    original_key = source.key(build, binary)
    order_list = list(source.roster())
    labels = [f'{n}-{m}' for n, m, _ in order_list]
    check({p.name for p in root.iterdir()} == set(labels), 'original coverage')
    if action == 'run':
        out.mkdir(mode=0o700)
    names = {p.name for p in out.iterdir()}
    check(names == {v+'.json' for v in labels[:len(names)]}, 'archive')
    seen, messages, waves, saved = set(), {}, {}, {}
    pairs, costs = Counter(), Counter()
    for j, (n, m, order) in enumerate(order_list, 1):
        p = root/f'{n}-{m}'
        stamp, seed, mode, arm, h, original = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, arm) == (original_key, n, m, order) and h not in seen and
              digest(p/'wave') == h, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        (cw59 if m == 'dip' else source.cw67).samples(w, m)
        x = np.asarray(w[m])
        check(np.isfinite(x).all(), 'input')
        msg = bytes.fromhex(original[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if n % 2 and m == 'null':
            cw49.cw45.common(waves[n-1]['null'], w[m], messages[n-1], msg)
        work = deepcopy(original)
        cw62.observation(work, n, m, msg, saved)
        check(not cw61.exposure(work, m, msg)['false_flags'], 'flag')
        truth, t = cw59.inspect(work, n, m, h)
        old = test.state(original, msg, m)
        print('original', p.name, old, flush=True)
        check(truth == msg and 'W' not in old, 'wrong original')
        begin = time.thread_time_ns()
        try_fit = eligible(original)
        y, strength = test.remove(x, original[0][0][2].split()) if try_fit else (x, [])
        cpu = time.thread_time_ns()-begin
        active = y is not x
        data = y.tobytes()
        new = sha256(data).hexdigest()
        identity = [tag, digest(p/'row.json'), new, strength, try_fit]
        receipt = out/(p.name+'.json')
        if action == 'run':
            check(not receipt.exists(), 'concurrent record')
            trial = test.capture(reader, data, order) if active else None
            with receipt.open('x') as f:
                json.dump([identity, cpu, trial], f)
        recorded, cpu, trial = json.loads(receipt.read_text())
        check(identity == recorded and type(cpu) is int and cpu > 0 and
              (trial is not None) == active == (h != new), 'evidence')
        after = test.state(trial, msg, m) if active else old
        print('pair', p.name, try_fit, active, old, after, flush=True)
        test.guard(old, after, m)
        check(not active or m in ('combined', 'partial'), 'unexpected activation')
        extra = test.inspect(trial, original, n, m, msg, new) if active else Counter()
        check(not active or old == 'MMMM', 'changed end')
        pairs[m, old, after] += 1
        costs.update(fits=int(try_fit), active=int(active), fit_ns=cpu,
                     original_ns=t['cw49_ns']+t['observer_ns'], native_ns=t['native_ns'],
                     extra_ns=extra['cw49_ns']+extra['observer_ns'])
        costs['peak'] = max(costs['peak'], t['peak'], extra['peak'])
        if j % 20 == 0:
            total = costs['original_ns']+costs['fit_ns']+costs['extra_ns']
            print('draw', n, dict(costs), total/costs['native_ns'], flush=True)
            check(2*total <= 3*costs['native_ns'] and costs['peak'] <= 65536, 'cost')
            costs.clear()
    check(len(seen) == len(list(root.iterdir())) == len(list(out.iterdir())) == 40
          and len({z[:14] for z in messages.values()}) == 2
          and key(reader, build, binary) == tag, 'coverage')
    print(dict(pairs))
    return 0 if pairs['combined', 'MMMM', 'EEEE'] == 2 else 3


if __name__ == '__main__':
    check(len(sys.argv) == 7 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(*(Path(s).resolve() for s in sys.argv[2:]), sys.argv[1]))
