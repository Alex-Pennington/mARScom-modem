# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66 saved-input mechanism check. Run after verify. Never change a delivered message."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest, pin
from cw49_audit import classify
import cw59
import cw62
from cw63_score import FOLDS, FS, SIZE, design, fit
from cw64_audit import native
import cw66
import cw66_reader

READER = 'feac2c0bd1aa1a168bd86a9a5b39b36e35292583a33a24b225be098c89d3a233'


def key(reader):
    check(digest(reader/'main.cpp') == READER and (reader/'pin').read_text()
          == pin(reader, cw66_reader.FILES)+' '+READER, 'reader pin')
    return pin(reader, cw66.FILES+('cw66_reader.py', 'cw66_intervention.py'))+' '+READER


def extrapolate(word, group):
    """Estimate on the opposite centers. Predict each entire held-out symbol."""
    train = FOLDS[1-group]
    hz, slope, coef, strength = fit(train, word[train])
    take = np.arange(SIZE).reshape(40, 128)[group::2].ravel()
    t = (take-SIZE/2)/FS
    ramp = np.minimum(1., np.minimum(take, SIZE-1-take)/96.)
    return strength, take, (design(t, hz, slope)@coef)*ramp


def remove(wave, fields):
    """Gate on native header and evidence only. Never use end, length or a case label."""
    if (fields[2] != '1' or fields[4:10] != '1 0 1 7 17 1'.split()
            or float(fields[15]) < 0):
        return wave, []
    start = round(float(fields[15]))+SIZE
    if start+SIZE > len(wave):
        return wave, []
    predictions = [extrapolate(wave[start:start+SIZE], k) for k in (0, 1)]
    strengths = [float(p[0]) for p in predictions]
    if min(strengths) < .25:
        return wave, strengths
    y = wave.copy()
    for _, indices, values in predictions:
        y[start+indices] -= values
    check(np.isfinite(y).all() and not np.array_equal(wave, y), 'invalid correction')
    return y, strengths


def capture(reader, data, first):
    rows = [None, None]
    for j in (first, 1-first):
        p = subprocess.run([reader/'pair', str(len(data)//8), str(j)], input=data,
                           capture_output=True, check=True, timeout=40)
        rows[j] = [p.stdout.decode().splitlines(), p.stderr.decode().splitlines()]
    return rows


def state(rows, truth, mode):
    (a, _), (b, _) = rows
    lines = [a[2], a[3]]+[s[6] if s[4].startswith('prefix ') else s[3] for s in (a, b)]
    return ''.join(classify(line, truth, mode) for line in lines)


def guard(before, after, mode):
    check('W' not in after and all(x != 'E' or y == 'E' for x, y in zip(before, after, strict=True)),
          'wrong delivery or loss')
    if mode in ('partial', 'cut', 'null', 'nullcw'):
        check(after == 'MMMM', 'negative end')


def inspect(rows, original, n, m, msg, h):
    for (a, _), (b, _) in zip(rows, original, strict=True):
        check(a[1].startswith(' '), 'unexpected reference')
        a[1] = msg.hex()+a[1]  # scorer metadata only, after both decodes
        x, y = a[2].split(), b[2].split()
        check(x[:10] == y[:10] and x[13:17] == y[13:17] and a[0] == b[0], 'header drift')
        check(native(a) and native(a)[0] == native(b)[0] == int.from_bytes(msg[:5], 'big'),
              'first word drift')
        cw62.recovery(a)
        a.pop()
    truth, result = cw59.inspect(rows, n, m, h)
    check(msg == truth, 'truth drift')
    return result


def run(root, out, reader, build, binary, action):
    check(all(not d.is_relative_to(ROOT) for d in (root, out, reader, build, binary)), 'external')
    source = cw66.key_for(build, binary)
    stamp = key(reader)
    check(cw66.archive(root) == 40, 'original coverage')
    if action == 'run':
        out.mkdir(mode=0o700)
    roster = list(cw66.roster())
    names = {p.name for p in out.iterdir()}
    check(names == {f'{n}-{m}.json' for n, m, _ in roster[:len(names)]}, 'prefix')
    seen, counts, amount = set(), Counter(), Counter()
    for n, m, order in roster:
        p = root/f'{n}-{m}'
        label = p.name
        data = (p/'wave').read_bytes()
        tag, seed, mode, arm, h, original = json.loads((p/'row.json').read_text())
        check((tag, seed, mode, arm) == (source, n, m, order) and h not in seen
              and sha256(data).hexdigest() == h, 'original')
        seen.add(h)
        fields = original[0][0][2].split()
        wave = np.frombuffer(data, np.float64)
        start = time.thread_time_ns()
        y, strengths = remove(wave, fields)
        cpu = time.thread_time_ns()-start
        active = y is not wave
        z = y.tobytes()
        new_hash = sha256(z).hexdigest()
        receipt = out/(label+'.json')
        meta = [stamp, digest(p/'row.json'), h, new_hash, order, strengths]
        if action == 'run':
            check(not receipt.exists(), 'concurrent record')
            rows = capture(reader, z, order) if active else None
            with receipt.open('x') as f:
                json.dump([meta, cpu, rows], f)
        saved, cpu, rows = json.loads(receipt.read_text())
        check(saved == meta and cpu > 0 and active == (rows is not None), 'result mismatch')
        msg = bytes.fromhex(original[0][0][1].split()[0])
        before = state(original, msg, m)
        after = state(rows, msg, m) if active else before
        counts[m, before, after] += 1
        amount['fit_ns'] += cpu
        amount['active'] += int(active)
        amount['fitted'] += int(bool(strengths))
        print('pair', label, active, before, after, cpu, flush=True)
        guard(before, after, m)
        if active:
            result = inspect(deepcopy(rows), original, n, m, msg, new_hash)
            amount['redecode_ns'] += result['cw49_ns']
            amount['observer_ns'] += result['observer_ns']
            amount['peak'] = max(amount['peak'], result['peak'])
        check(active == (m in ('partial', 'third', 'combined')), 'activation mismatch')
    check(len(seen) == len(list(out.iterdir())) == 40 and key(reader) == stamp, 'coverage')
    print('transitions', dict(counts))
    print('extra costs', dict(amount))
    return 0 if counts['combined', 'MMMM', 'EEEE'] == 2 else 3


if __name__ == '__main__':
    check(len(sys.argv) == 7 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(*(Path(s).resolve() for s in sys.argv[2:]), sys.argv[1]))
