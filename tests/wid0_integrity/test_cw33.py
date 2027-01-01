# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import cw32
import cw33 as d


class CW33(unittest.TestCase):
    def test_disjoint(self):
        s, a, b = [set(d.roster(g)) for g in range(3)]
        self.assertEqual(s, {(26132504, m) for m in d.PINS32})
        self.assertLess(s, set(cw32.roster(1)))
        self.assertEqual([len(x) for x in (s, a, b, s|a|b)], [6, 24, 24, 54])
        old = {n for run in (d.cw30, cw32) for group in run.GROUPS for n in group}
        self.assertFalse(old & {n for n, m in a|b})
        self.assertFalse({n for n, m in a} & {n for n, m in b})

    def test_guard(self):
        x = d.cw28.cw08.c.parse('0 0 1 4229 1 0 1 7 17 1 0 -1 2 3 1 8837 nine-fixed '+'41'*10)
        v = int.from_bytes(x.got[:5], 'big')
        w = [f'0 .7 1 0 {v} {v} {v}']*2 + ['0 .24 1 1 9 8 8']
        self.assertTrue(d.permitted(x, w))
        for edit in (dict(raw=83), dict(got=x.got[:-1]), dict(attempt=0), dict(eom=1),
                     dict(acq=0), dict(wid=1), dict(k=9), dict(ok=0)):
            self.assertFalse(d.permitted(x._replace(**edit), w))
        self.assertFalse(d.permitted(x, w[:-1]))
        self.assertFalse(d.permitted(x, [w[0], w[1].replace(str(v), '5', 1), w[2]]))

    def test_selection(self):
        t = Counter(records=6, primary_EE=3, primary_ME=1, short_EE=1, short_MM=1,
                    base_ns=80, scan_ns=30, extra_ns=10, rss=65536, matched_gains=1)
        self.assertTrue(d.passed(t, 0))
        t['primary_ME'], t['primary_MM'], t['matched_gains'] = 0, 1, 0
        self.assertFalse(d.passed(t, 0))
        t['short_MM'], t['short_ME'] = 0, 1
        with self.assertRaises(ValueError):
            d.passed(t, 0)

    def test_cpp_prefix_gate(self):
        fixture = r"""
#include <cassert>
#include <string>
#include <vector>
struct RxResult {
    bool eom=false, acquired=true, payload_attempted=true;
    struct { bool checksum_ok=true; int raw=17, waveform=0, constraint=7, interleaver=1; } wid;
    int blocks_decoded=3;
    std::string bytes = std::string(15, char(0xf1));
};
struct Cw06Word { int arm; long long first, second, last; };
#include "cw33_prefix.inc"
int main() {
    RxResult x;
    constexpr long long v = 0xf1f1f1f1f1LL;
    std::vector<Cw06Word> w(3, {0,v,v,v});
    w.push_back({0,8,9,9});
    assert(cw33_prefix(x,w));
    for (int i=0; i<3; ++i) {
        for (auto member : {&Cw06Word::first, &Cw06Word::second, &Cw06Word::last}) {
            auto z=w;
            z[i].*member ^= 1;
            assert(!cw33_prefix(x,z));
        }
    }
    x.eom=true;
    assert(!cw33_prefix(x,w));
}
"""
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'fixture'
            subprocess.run(['g++', '-std=c++17', '-I'+str(d.HERE), '-x', 'c++', '-', '-o', exe],
                           input=fixture, text=True, check=True, timeout=15)
            subprocess.run([exe], cwd=tmp, check=True, timeout=5)

    def test_idle(self):
        stages = ['0 native', '2 global']
        d.check_idle(True, True, False, stages)
        d.check_idle(False, True, False, stages[:1])
        for flags in [(False, True, False), (True, True, True), (True, False, False)]:
            with self.assertRaises(ValueError):
                d.check_idle(*flags, stages)
        key = 'binary headers scorer'
        old = 'binary headers 5be5628c97b3b46bad7a0d22061f0b552f4f562fbb746fc07a651d2d89e3ae88'
        self.assertTrue(d.build_matches(old, key, 26132504, 'dual'))
        self.assertFalse(d.build_matches(old, key, 26132504, 'dip'))
        self.assertFalse(d.build_matches(old, key, 26132904, 'dual'))
        self.assertFalse(d.build_matches('x'+old, key, 26132504, 'dual'))
