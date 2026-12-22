# SPDX-License-Identifier: GPL-3.0-or-later
"""Invented receiver outcomes. No modem runs or fleet evidence."""
from collections import Counter
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from payload_audit import block_errors, count, exports, fixture, group, worker


class Audit(unittest.TestCase):
    def test_payload(self):
        self.assertEqual(fixture(4540999), worker.SMOKE)
        self.assertEqual(list(block_errors('00'*6, '03'+'00'*5, '06'+'00'*4+'01')),
                         [(2, 2, 1, 1), (0, 1, 0, 1)])
        with self.assertRaises(ValueError):
            count([[4540999], '00'*12, [[], []]], Counter())

    def test_receipts(self):
        with TemporaryDirectory() as d:
            roots = [Path(d)/a for a in ('aarch64', 'x86_64')]
            for root in roots:
                for name, _, tasks in worker.tasks(root.name):
                    rows = []
                    for t in tasks:
                        ref = fixture(t[0])
                        a = [1, 1, 1, 4*len(ref), 4, 0, 0, 0, 100, 110, 0, 0, 12, ref]
                        if t[8] == 'null':
                            a[1:4] = [0, 0, -1]
                            a[-1] = ''
                        p = a.copy()
                        if name == 'batch-0001':
                            a[5:7] = [1, 1]
                            p[5:8] = [1, 1, 1]
                            a[-1] = f'{int(ref[:2], 16)^1:02x}' + ref[2:]
                            p[-1] = ref[:10] + f'{int(ref[10:12], 16)^6:02x}' + ref[12:]
                        rows.append([t, ref, [a, p]])
                    (root/name).mkdir(parents=True)
                    (root/name/'result.json').write_text(json.dumps([name, root.name, rows]))
            classes, counts = Counter(), Counter()
            for arch, row in exports(*roots):
                classes[arch, group(row[0])] += 1
                count(row, counts)
            self.assertEqual(classes['aarch64', 'primary'], 10368)
            self.assertEqual(classes['x86_64', 'primary'], 10352)
            self.assertEqual(classes['x86_64', 'pilot'], 16)
            for root in roots:
                self.assertEqual(classes[root.name, 'bridge'], 144)
                self.assertEqual(classes[root.name, 'null'], 96)
            self.assertEqual(counts['worsened'], 32)
            self.assertEqual(counts['pairs_with_clean_block_damaged'], 32)
            self.assertEqual(counts['introduced_bits'], 64)
            self.assertEqual(counts['repaired_bits'], 32)


if __name__ == '__main__':
    unittest.main()
