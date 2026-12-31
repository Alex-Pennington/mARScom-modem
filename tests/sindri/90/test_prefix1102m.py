# SPDX-License-Identifier: GPL-3.0-or-later
import itertools
import unittest

import prefix1102m as p


class Boundary(unittest.TestCase):
    def test_events(self):
        # Enumerate the short spans without DP, including the no-remerge rule.
        for d in range(1, 13):
            paths = []
            for bits in itertools.product((0, 1), repeat=d-1):
                state = cost = 0
                flips = []
                for j, bit in enumerate((1, *bits)):
                    if bit:
                        flips.append(p.BITS-d+j)
                    reg = state | bit << 6
                    cost += sum(bin(reg & g).count('1') % 2 for g in (91, 121))
                    state = reg >> 1
                    if state == 0:
                        break
                if state:
                    paths.append((cost, len(flips), tuple(flips)))
            w, _, pos = min(paths)
            self.assertEqual((w, pos), p.event(d))

    def test_bit_order(self):
        base = bytes(720)
        self.assertEqual(p.claim_for(base, 16)[358:361], bytes([0x15, 0x73, 0]))
        for d in range(6, 26):
            out = p.claim_for(base, d)
            self.assertEqual(out[360:], base[360:])
            self.assertEqual(out[:359] != base[:359], d > 8)

    @staticmethod
    def rows():
        for i in range(5):
            for d, side in p.grid(i):
                w = p.event(d)[0] if d else 0
                yield dict(seed=p.FIRST+i, distance=d, side=side, support=[w, w, int(d > 0)],
                           wave=f"{2*i+int(side == 'clip'):064x}", read_ns=1, total_ns=2,
                           real=False, verdict='content not verifiable', credit=0,
                           wrong_bytes=0, prior='real')

    def test_scope(self):
        rows = list(self.rows())
        self.assertEqual(len(rows), 126)
        self.assertEqual(len(p.audit(rows)), 10)
        for invalid in [rows[:-1], rows+[rows[0]]]:
            with self.assertRaises(ValueError):
                p.audit(invalid)
        for bad in [dict(prior=''), dict(real=True), dict(credit=720), dict(read_ns=0),
                    dict(support=[1, 1, 0]), dict(wave='d'*64), dict(wrong_bytes=1)]:
            with self.assertRaises(ValueError):
                p.audit([dict(rows[0], **bad), *rows[1:]])

    def test_false_prefix(self):
        rows = list(self.rows())
        one = next(r for r in rows if r['distance'] == 16 and r['side'] == 'clip')
        one.update(credit=359, wrong_bytes=1, prior='NOT REAL')
        g = p.audit(rows)[one['seed'], 'clip']
        self.assertEqual((g['err_credit'], g['err_real'], g['flag_wrong']), (1, 0, 1))
        one['credit'] = 358
        with self.assertRaises(ValueError):
            p.audit(rows)
