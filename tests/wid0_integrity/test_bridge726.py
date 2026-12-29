# SPDX-License-Identifier: GPL-3.0-or-later
"""Invented receipts exercise the diagnostic only. No radio or receiver runs."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import bridge726 as b


def flip(ref, mask):
    return f'{int(ref[:2], 16) ^ mask:02x}' + ref[2:]


def row(t, x86):
    seed = t[0]
    ref = b.fixture(seed)
    a = [1, 1, 1, 4*len(ref), 4, 0, 0, 0, 100, 110, 0, 0, 12, ref]
    if t[8] == 'null':
        a[1:4] = [0, 0, -1]
        a[-1] = ''
    if seed == 5000000 and x86:
        a[8:10] = [105, 119]
    if seed == 5000001:
        a[-1] = flip(ref, 2 if x86 else 1)
    if seed == 5000002 and x86:
        a[-1] = flip(ref, 1)
    if seed == 5000003:
        a[:4] = [int(x86), 0, 0, -1]
        a[-1] = ''
    if seed == 5000005:
        a[-1] = flip(ref, 1)
        if x86:
            a[3], a[-1] = 8, ref[:2]
    p = a.copy()
    if seed in (5000004, 4900000, 4800016, 4900016, 4800017, 5000006, 5000007):
        a[5:7], p[5:8] = [1, 1], [1, 1, 1]
        if seed == 4800017:
            p[-1] = flip(ref, 7)
        elif seed == 5000006:
            p[7] = int(x86)
        elif seed == 5000007:
            p[2:4], p[-1] = [0, -1], ''
        else:
            a[-1] = flip(ref, 1)
    return [t, ref, [a, p]]


def fake_export(root):
    lines = []
    for (name, _), tasks in b.frozen.roster(root.name).items():
        rows = [row(t, root.name == 'x86_64') for t in tasks]
        data = json.dumps([name, root.name, rows]).encode()
        (root/name).mkdir(parents=True)
        (root/name/'result.json').write_bytes(data)
        lines.append(f'{name} {sha256(data).hexdigest()}\n')
    return ('test-only', sha256(''.join(sorted(lines)).encode()).hexdigest())


class TestBridge(unittest.TestCase):
    def test_public_design(self):
        self.assertEqual(b.coverage(), dict(
            primary_cells=162, bridge_cells=144, missing_cells=18,
            missing_snr_delay=[(-1, 2)], by_snr={-5: 54, -3: 54, -1: 36},
            order_by_offset=[(-75, '01'), (75, '10')],
            same_settings_as_loss=[5000098]))

    def test_unverified_table(self):
        with self.assertRaisesRegex(ValueError, 'changed public table'):
            b.coverage('type,snr_db,delay_ms')

    def test_pairing(self):
        left = {t[0]: row(t, False) for rows in b.frozen.roster('aarch64').values()
                for t in rows if t[0] in b.SHARED}
        right = deepcopy(left)
        with self.assertRaisesRegex(ValueError, 'comparison'):
            b.compare(left, right, [5000000])
        right[5000000][1] = flip(right[5000000][1], 1)
        with self.assertRaisesRegex(ValueError, 'reference'):
            b.compare(left, right, [])
        right[5000000][0][1] += 1
        with self.assertRaisesRegex(ValueError, 'channel'):
            b.compare(left, right, [])
        del right[5000000]
        with self.assertRaisesRegex(ValueError, 'shared'):
            b.compare(left, right, [])

    def test_snapshots(self):
        with TemporaryDirectory() as work:
            arm, x86 = [Path(work)/arch for arch in ('aarch64', 'x86_64')]
            pins = {r.name: fake_export(r) for r in (arm, x86)}
            # Real public digests must refuse the invented data.
            with self.assertRaisesRegex(ValueError, 'digest'):
                b.diagnose(arm, x86)
            with patch.dict(b.PINS, pins):
                with self.assertRaisesRegex(ValueError, 'digest'):
                    b.diagnose(x86, arm)
                report = b.diagnose(arm, x86)
                self.assertFalse(report['frozen_screen_pass'])
                self.assertFalse(report['checks']['bridge_match'])
                self.assertFalse(report['checks']['integrity'])
                self.assertTrue(report['checks']['null_clean'])
                self.assertEqual(report['primary']['n'], 20720)
                self.assertEqual(report['primary']['gains'], 2)
                self.assertEqual(report['primary']['new_wrong'], 1)
                self.assertEqual(report['primary']['losses'], 1)
                self.assertEqual(report['arm64']['stock_to_locked']['primary']['lost_exact_bits'], 3)
                self.assertEqual(report['x86_64']['groups']['pilot']['gains'], 1)
                for arch in ('arm64', 'x86_64'):
                    self.assertEqual(report[arch]['tasks'], 709)
                    self.assertEqual(report[arch]['groups']['null']['n'], 96)
                    self.assertEqual(report[arch]['groups']['bridge']['gains'], 1)
                bridge = report['bridge']
                self.assertEqual(bridge['different'], 5)
                self.assertEqual(bridge['first_field'], {
                    'stock.payload': 2, 'stock.acquired': 1,
                    'stock.end_bit': 1, 'predictive.blocked': 1})
                self.assertEqual(bridge['fields']['stock.payload'], 3)
                self.assertEqual(bridge['counts']['outcome_triplet_diff'], 1)
                self.assertEqual(bridge['counts']['different_fields_same_outcome'], 4)
                self.assertEqual(bridge['counts']['arm_stock_exact_only'], 1)
                self.assertEqual(bridge['counts']['same_seed_gain'], 1)
                for name, table in bridge['arm_to_x86'].items():
                    self.assertEqual(sum(table.values()), 144)
                    self.assertEqual(table['EW'], 1)
                    self.assertEqual(table['MM'], 1 + int(name == 'predictive'))
                    self.assertEqual(bridge['counts'][name+'_wrong_payload_diff'], 1)
                    self.assertEqual(bridge['counts'][name+'_wrong_bits_apart'], 2)
                    self.assertEqual(bridge['counts'][name+'_wrong_unaligned'], 1)
                out = json.dumps(report)
                for value in (work, '5000001', b.fixture(5000001)):
                    self.assertNotIn(value, out)
                f = arm/'smoke'/'result.json'
                f.write_bytes(f.read_bytes() + b' ')
                with self.assertRaisesRegex(ValueError, 'digest'):
                    b.diagnose(arm, x86)
                with self.assertRaisesRegex(ValueError, 'digest'):
                    b.groups(arm, arm.name)
                f.unlink()
                with self.assertRaisesRegex(ValueError, 'roster'):
                    b.diagnose(arm, x86)


if __name__ == '__main__':
    unittest.main()
