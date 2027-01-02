# SPDX-License-Identifier: GPL-3.0-or-later
"""Read saved CW61 evidence only, after running the frozen verifier."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

from cw01_stock import check
from cw36 import trace, cw35
from cw49_audit import classify
from cw60_audit import blind, validate_cut

MODES = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual', 'dip', 'partial', 'third', 'combined')


def word2(lines, arm, final):
    stages = [s.split() for s in lines if len(s.split()) == 7 and s.split()[0] == str(arm)]
    check(len(stages) >= 2, 'word two missing')
    values = tuple(int(v) for v in stages[1][-3:])
    check(all(0 <= x < 2**40 for x in values) and len(final) >= 10
          and values[-1].to_bytes(5, 'big') == final[5:10], 'final word mismatch')
    return values


def error_counts(values, ref):
    return tuple((x ^ ref).bit_count() for x in values)


def recovery_scope(lines):
    # Post hoc eligibility only. The delay measurement must still be nonzero.
    native = [s.split() for s in lines if len(s.split()) == 7 and s.startswith('0 ')]
    check(len(native) >= 2, 'native quality missing')
    _, q, alternate, weak, *_ = native[1]
    quality = float(q)
    check(math.isfinite(quality) and quality >= 0 and alternate in ('0', '1')
          and weak in ('0', '1'), 'boundary fields')
    check(abs(quality-.32) > 1.e-11 and abs(quality-.25) > 1.e-11,
          'rounded boundary')
    check((quality < .25) == (weak == '1'), 'boundary weakness')
    return quality, weak == '0' and quality < .32 and alternate == '1'


def observe(lines, msg, state):
    i, = [k for k, v in enumerate(lines) if v.startswith('observer ')]
    active, end, a, b, *limits = map(int, lines[i].split()[3:])
    views = [v.split() for v in lines[i+1:i+3]]
    pair = all(v[9:11] == ['1', '1'] for v in views)
    hit = blind(lines)
    t = Counter(flag=int(hit), false_flag=int(hit and state[0] == 'E'), complete=int(pair))
    if state[0] == 'M':
        check(not (active or pair or hit), 'view without native end')
        return t, {}
    # Take the copy after local rather than the first set of native records.
    loc, = [k for k in range(i) if lines[k].startswith('local ')]
    native = word2(lines[loc+3:i], 0, bytes.fromhex(lines[2].split()[17]))
    ref = int.from_bytes(msg[5:10], 'big')
    exact = state[0] == 'E'
    competing = native[0] ^ native[1]
    exposed = bool(exact and competing and pair)
    t.update(exact=int(exact), exact_two=int(exact and pair),
             exact_competing=int(exact and bool(competing)), exposed=int(exposed),
             aligned=int(exposed and end == a == b and limits == [0, 0, 0]))
    q, eligible = recovery_scope(lines[loc+3:i])
    t['eligible_before_delay'] = int(eligible)
    t['rescore_changed_at_final'] = int(native[1] != native[2])
    detail = dict(q=q, native=error_counts(native, ref), changed=competing.bit_count(),
                  hits=[int(v[0]) for v in views])
    if pair:
        check(active == 1, 'inactive pair')
        left, right = [word2(lines[i+3:], arm, bytes.fromhex(v[17]))
                       for arm, v in enumerate(views, 1)]
        detail['local'] = [error_counts(x, ref) for x in (left, right)]
        detail['shared'] = tuple(((x ^ ref) & (y ^ ref)).bit_count()
                                 for x, y in zip(left, right))
        t['shared_first'] = int(detail['shared'][0] > 0)
        t['shared_final'] = int(detail['shared'][2] > 0)
        t['same_stages'] = int(left == right)
        t['both_exact'] = int(all(bytes.fromhex(v[17]) == msg for v in views))
    return t, detail


def noise(lines):
    t = Counter()
    for token in lines[0].split()[2:]:
        fixed, _, _, ok, _, _, support, fields = trace(token, 0)
        if fixed == 1:
            t['single'] += 1
            t['count_parity'] += int(any(map(cw35.parity, fields)))
            t['wid_check'] += int(ok)
            t['guard_eligible'] += int(support >= 0)
    return t


def audit(root):
    expected = [(base+odd, mode, (d+i+odd) % 2)
                for d, base in enumerate((26143004, 26143104))
                for i, mode in enumerate(MODES) for odd in (0, 1)]
    actual = {p.name for p in root.iterdir()}
    prefix = expected[:len(actual)]
    check(actual and actual == {f'{n}-{m}' for n, m, _ in prefix}, 'wrong saved prefix')
    seen, messages, keys, draws = set(), {}, set(), set()
    total, costs, paired = Counter(), Counter(), {}
    qualities = []
    for n, m, order in prefix:
        folder = root/f'{n}-{m}'
        key, seed, mode, arm, h, rows = json.loads((folder/'row.json').read_text())
        keys.add(key)
        wave = (folder/'wave').read_bytes()
        check((seed, mode, arm) == (n, m, order) and h not in seen and len(keys) == 1
              and sha256(wave).hexdigest() == h, 'identity')
        seen.add(h)
        (a, _), (b, log) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and msg == bytes.fromhex(b[1].split()[0])
              and messages.setdefault(n & ~1, msg[:14]) == msg[:14], 'reference')
        for k, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(k)], 'arm')
            obs, = [s.split() for s in lines if s.startswith('observer ')]
            costs['peak'] = max(costs['peak'], int(obs[2]))
        costs['native'] += int(a[1].split()[1])
        costs['cw49'] += sum(map(int, b[1].split()[1:3])) + int(log[-1].split()[1])
        costs['observer'] += int(obs[1])
        labels = [a[2], a[3]]+[x[6] if x[4].startswith('prefix ') else x[3] for x in (a, b)]
        state = ''.join(classify(line, msg, m) for line in labels)
        if m in ('clean', 'other'):
            check(state == 'EEEE', 'positive')
            total['positive'] += 1
        elif m in ('cut', 'partial'):
            check(state == 'MMMM', 'cut')
            total['cut'] += 1
            if m == 'partial' and not (root/f'{n}-combined').exists():
                total['cut_no_full_partner'] += 1
                if not (root/f'{n}-third').exists():
                    print(n, 'partial verified by noise contrast only')
                    continue
            validate_cut(root, n, m, wave)
        elif m.startswith('null'):
            check(state == 'MMMM', 'noise completion')
            total['noise'] += 1
            for j in (0, 3):
                total[f'id{j}'] += int(labels[j].split()[4])
                total[f'attempt{j}'] += int(labels[j].split()[9])
            counts = noise(a)
            if counts['count_parity']:
                draws.add(n & ~1)
            total.update(counts)
        else:
            counts, detail = observe(a, msg, state)
            check((counts, detail) == observe(b, msg, state), 'guard changed observation')
            if detail:
                qualities.append(detail['q'])
                loc, = [i for i, s in enumerate(a) if s.startswith('local ')]
                values = word2(a[loc+3:], 0, bytes.fromhex(a[2].split()[17]))
                check(values == word2(a[4:loc], 0, bytes.fromhex(a[2].split()[17])),
                      'native word copy')
                if n % 2 == 0:
                    paired[n, m] = values
                elif (n-1, m) in paired:
                    even = paired[n-1, m]
                    total['matched_lengths'] += 1
                    total['same_word2_passes'] += int(values == even)
                    if values[0] != values[1] or even[0] != even[1]:
                        print(n-1, m, 'common changed bits',
                              ((values[0] ^ values[1]) & (even[0] ^ even[1])).bit_count())
            total[state] += 1
            total.update(counts)
            print(n, m, state, dict(counts), detail)
    check(len(set(messages.values())) == len(messages), 'duplicate prefix')
    if qualities:
        print('native quality range', min(qualities), max(qualities))
    print('pairs', len(seen), 'parity draws', len(draws), dict(total))
    print('CPU ns and peak KiB', dict(costs))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
