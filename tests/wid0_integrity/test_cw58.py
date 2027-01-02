# SPDX-License-Identifier: GPL-3.0-or-later
"""Logic controls only. There is no channel or decoding gain in these tests."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import cw58
import cw58_audit
from cw01_stock import HERE
from cw02 import replace

# Compile the exact trigger fragment (with the same change as cw29.build)
# and unmodified veto. The scaffolding supplies observations, never samples.
FIXTURE = r'''
#include <cmath>
#include <iostream>
#include <string>
#include <vector>
using std::size_t;
struct RxResult {
    struct { bool checksum_ok=true; int raw=17, waveform=0, interleaver=1, constraint=7; } wid;
    bool eom=true, payload_attempted=true;
    long eom_bit=120;
    std::string bytes=std::string(15, '\0');
};
struct Cw06Word {
    int arm; double quality=.5; bool alt=true, weak=false;
    long long first=0, second=0, last=0;
};
std::vector<Cw06Word> cw06_words;
struct AppDRx {
    struct Cw06Trial { RxResult decoded; };
    TRIGGER
};
#include "cw29_veto.inc"
int main() {
    AppDRx rx;
    rx.cw23_narrow.assign(60, 1);
    rx.cw23_wide.assign(60, 2);
    rx.cw23_frames=3;
    for (int len : {14,15}) for (int bad2 : {0,1}) for (int bad3 : {0,1})
    for (int copy : {0,1}) for (int unstable : {0,1}) {
        RxResult x;
        x.bytes.resize(len);
        x.eom_bit=8*len;
        x.bytes[9]=bad2;
        x.bytes.back()=bad3;
        AppDRx::Cw06Trial views[2];
        cw06_words.clear();
        for (int arm=0;arm<3;++arm) {
            if (arm) {
                views[arm-1].decoded=x;
                views[arm-1].decoded.bytes[9]=bad2*copy;
                views[arm-1].decoded.bytes.back()=0;
            }
            cw06_words.push_back({arm});
            int second=arm ? bad2*copy : bad2;
            cw06_words.push_back({arm,.5,true,false,second,second,second});
            cw06_words.push_back({arm,.5,true,false,arm==2 ? unstable : 0,
                                  arm ? 0 : 1,arm ? 0 : bad3});
        }
        int j=rx.cw23_word(x);
        std::cout<<j<<" "<<cw29_conflict(x,j,views,cw06_words)<<"\n";
    }
}
'''


def cases():
    for n in (14, 15):
        for bad2 in (0, 1):
            for bad3 in (0, 1):
                for copy in (0, 1):
                    for unstable in (0, 1):
                        yield n, bad2, bad3, copy, unstable


def row(got, acquired=1):
    return (f'0 0 {acquired} 0 1 0 1 7 17 1 1 {8*len(got)} 4 1 1 '
            f'0 single-fixed {got.hex()}')


def fixture(n, bad2, bad3, copy, unstable):
    msg = bytes(n)
    got = bytes(9)+bytes([bad2])+bytes(n-11)+bytes([bad3])
    observed = bytes(9)+bytes([bad2*copy])+bytes(n-10)
    active = n == 15
    blocked = bool(active and bad3 and not unstable and (not bad2 or copy))
    native = row(got)
    decision = '0 0 1 0 1 0 1 7 17 1 0 -1 4 1 1 0 single-fixed -' if blocked else native
    stock = ['0 0.5 1 0 0 0 0', f'0 0.5 1 0 {bad2} {bad2} {bad2}',
             f'0 0.5 1 0 0 1 {bad3}']
    empty = '0 0 0 0 0 0 0 0 0 0 0 -1 0 0 0 0 - -'
    arms, local = [], []
    for i, windows in enumerate((40, 20), 1):
        arms.append(f'{windows} {windows} '+row(observed, 0)[4:] if active else empty)
        if active:
            second = bad2*copy
            local.extend([f'{i} 0.5 1 0 0 0 0', f'{i} 0.5 1 0 {second} {second} {second}',
                          f'{i} 0.5 1 0 {unstable if i == 2 else 0} 0 0'])
    raw = [msg.hex(), native, decision, empty, empty, *stock, 'local 2' if active else 'local -1',
           *arms, *stock, *local]
    logs = [f'{width} {k*256} {width//256} 1' for width in (256, 512)
            for k in range(40, 48)]+['activity 3 8 8 8 8', 'scan 1']
    return raw, logs, msg


class Veto(unittest.TestCase):
    def test_predicates(self):
        source = (HERE/'cw23_views.inc').read_text().split('// Counterfactual only.')[0]
        source = replace(source, '!(w.quality >= .25 && w.quality < .32)', '!(w.quality >= .25)')
        with TemporaryDirectory() as d:
            path = Path(d)/'gate'
            subprocess.run(['g++', '-std=c++17', '-I', HERE, '-x', 'c++', '-', '-o', path],
                           text=True, input=FIXTURE.replace('TRIGGER', source), check=True, timeout=20)
            decisions = subprocess.check_output([path], text=True, timeout=5).splitlines()
        for case, result in zip(cases(), decisions, strict=True):
            n, bad2, bad3, copy, unstable = case
            with self.subTest(case=case):
                t = cw58.inspect(*fixture(*case))
                reason = ('short' if n == 14 else 'view1_outside' if bad2 and not copy else
                          'view1_unchanged' if not bad3 else 'view2_unstable' if unstable else 'veto')
                state = 'W' if bad2 or bad3 else 'E'
                self.assertEqual(t[f'{n}_{state}_{reason}'], 1)
                self.assertEqual(t['copied_bad2'], int(n == 15 and bad2 and bad3 and copy))
                self.assertEqual(result, f'{2 if n == 15 else -1} {int(reason == "veto")}')

    def test_no_false_attribution(self):
        raw, logs, msg = fixture(15, 1, 1, 1, 0)
        with self.assertRaisesRegex(ValueError, 'activation disagreement'):
            cw58.inspect(raw, logs[1:], msg)
        raw[2] = raw[1]
        with self.assertRaisesRegex(ValueError, 'veto disagreement'):
            cw58.inspect(raw, logs, msg)

    def test_report_bounds(self):
        tables = cw58_audit.overlap(21, 10, 1, 17)
        self.assertTrue(all(s+t+b == 17 for s, t, b in tables))
        self.assertEqual(min(s+b for s, t, b in tables), 7)
        self.assertEqual(min(s for s, t, b in tables), 6)
        self.assertEqual(max(b for s, t, b in tables), 1)
        self.assertIn((6, 10, 1), tables)
        self.assertIn((17, 0, 0), tables)
        with self.assertRaises(ValueError):
            cw58_audit.overlap(21, 10, 1, 33)

    def test_draws(self):
        used = set()
        for name, seeds in cw58.SETS.items():
            rows = list(cw58.roster(seeds))
            self.assertEqual(len(rows), 56)
            ids = {(n, m) for _, n, m, _ in rows}
            self.assertEqual(len(ids), 56)
            self.assertFalse(ids & used)
            used.update(ids)
            for n, m in ids:
                self.assertEqual(27500000 <= n < 27510000, name == 'challenge')
                self.assertFalse(27400000 <= n < 27440000)


if __name__ == '__main__':
    unittest.main()
