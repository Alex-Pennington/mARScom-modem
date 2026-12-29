# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic layout tests. No simulation or real receipts."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import flat_receipts as f


class Adapter(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.raw = b'["dummy"]\n'
        self.index = ('smoke '+sha256(self.raw).hexdigest()+'\n').encode()
        self.spec = [('test', ('request', sha256(self.index).hexdigest()), {'smoke'})]
        self.files = {'test/results/smoke.json': self.raw, 'test/lineage.json': b'[1]',
                      'test/DIGEST-LINES.txt': self.index}
        lines = []
        for name, data in self.files.items():
            p = self.root/name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            lines.append(sha256(data).hexdigest()+'  ./'+name+'\n')
        self.manifest = self.root/'MANIFEST.sha256'
        self.manifest.write_text(''.join(lines))
        self.pin = sha256(self.manifest.read_bytes()).hexdigest()

    def test_rosters(self):
        self.assertEqual([len(tasks) for _, _, tasks in f.lanes()], [709, 25, 709, 25])

    def test_default_preflight_only(self):
        with patch.object(f, 'MANIFEST', self.pin), patch.object(f, 'lanes', return_value=self.spec), \
                patch.object(f, 'diagnose') as gate, patch.object(f, 'early') as early:
            self.assertEqual(f.inspect(self.root), dict(byte_checks={'request': 1},
                                                      lineage_reviewed_by_caller=False))
            gate.assert_not_called()
            early.assert_not_called()
        self.assertEqual(f.image(self.root, self.pin), self.files)

    def test_copy(self):
        with TemporaryDirectory() as dest:
            f.stage(f.image(self.root, self.pin), self.spec, Path(dest))
            self.assertEqual((Path(dest)/'test/smoke/result.json').read_bytes(), self.raw)

    def test_wrong_index_pin_and_roster(self):
        for change in [{'test/DIGEST-LINES.txt': self.index.rstrip()},
                       {'test/results/extra.json': self.raw}, {'test/lineage.json': b'[]'},
                       {'test/results/smoke.json': b'[]'}]:
            with TemporaryDirectory() as dest, self.assertRaises(ValueError):
                f.stage(self.files | change, self.spec, Path(dest))
        with TemporaryDirectory() as dest, self.assertRaisesRegex(ValueError, 'export pin'):
            f.stage(self.files, [('test', ('request', '0'*64), {'smoke'})], Path(dest))

    def test_manifest(self):
        with self.assertRaises(ValueError):
            f.image(self.root, '0'*64)
        path = self.root/'test/results/smoke.json'
        path.write_bytes(b'[]')
        with self.assertRaises(ValueError):
            f.image(self.root, self.pin)
        path.unlink()
        with self.assertRaises(ValueError):
            f.image(self.root, self.pin)
        path.symlink_to(self.manifest)
        with self.assertRaises(ValueError):
            f.image(self.root, self.pin)

    def test_dispatch_uses_private_copy_then_removes_it(self):
        def endpoint(left, right):
            self.assertEqual((left.name, right.name), ('39-arm64', '39-x86_64'))
            self.assertEqual((left.parent/'test/smoke/result.json').read_bytes(), self.raw)
            return 'synthetic'
        with patch.object(f, 'MANIFEST', self.pin), patch.object(f, 'lanes', return_value=self.spec), \
                patch.object(f, 'diagnose', side_effect=endpoint), patch.object(f, 'early') as early:
            self.assertEqual(f.inspect(self.root, True)['endpoint'], 'synthetic')
            self.assertFalse(early.call_args.args[0].exists())
