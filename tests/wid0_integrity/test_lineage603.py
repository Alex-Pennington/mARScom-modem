# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise rejection paths using synthetic records only."""
from hashlib import sha256
import json
import unittest

from lineage603 import BUNDLES, review


class Lineage(unittest.TestCase):
    def setUp(self):
        self.row = dict(task='smoke', key='1'*32, arch='aarch64', exit=0, bundle=BUNDLES['34'],
                        argv=['/usr/bin/python3', '-I', 'worker.py', 'smoke', '4540999',
                              'aarch64', '../attempt'], started=2, finished=4, cpu_seconds=1,
                        rss_kib=256, receipt_zip_sha256='f'*64, result_sha256=sha256(b'[]').hexdigest())
        self.doc = dict(label='34-arm64', request='id', export_digest='digest',
                        tasks=[self.row], accepted=1)

    def check(self):
        return review({'34-arm64/lineage.json': json.dumps(self.doc),
                       '34-arm64/results/smoke.json': b'[]'},
                      '34-arm64', ('id', 'digest'), {'smoke'})

    def test_smoke(self):
        self.assertEqual(self.check()['tasks'], 1)

    def test_mismatches(self):
        for k, v in dict(exit=1, bundle='bad', result_sha256='0'*64, receipt_zip_sha256='x',
                         arch='x86_64', argv=[], finished=1, cpu_seconds=float('nan'), rss_kib=-1).items():
            with self.subTest(field=k):
                self.doc['tasks'] = [{**self.row, k: v}]
                with self.assertRaises(ValueError):
                    self.check()

    def test_duplicate(self):
        self.doc['tasks'].append(self.row)
        with self.assertRaises(ValueError):
            self.check()

    def test_request(self):
        self.doc['request'] = 'other'
        with self.assertRaises(ValueError):
            self.check()
