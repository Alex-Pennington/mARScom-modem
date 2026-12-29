# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic checks for sharp roster bounds, without receiver data."""
from collections import Counter
from itertools import combinations, product
import unittest

from slots894 import LOSS, LANES, bounds, cells, design, fewest, group, limits


class SlotTests(unittest.TestCase):
    def test_limits_exhaustive(self):
        for n in range(9):
            for hits in range(n+1):
                for gains in range(n+1):
                    possible = {sum(i < hits for i in selected)
                                for selected in combinations(range(n), gains)}
                    lo, hi = limits(n, hits, gains)
                    self.assertEqual(possible, set(range(lo, hi+1)))
        for args in [(0,1,0), (2,1,3), (1,0,-1)]:
            with self.assertRaises(ValueError):
                limits(*args)

    def test_joint_and_lengths(self):
        rows = [('arm', [(17,'10'),(17,'10'),(18,'01')], 2),
                ('x86', [(17,'01'),(19,'10')], 1),
                ('arm', [(20,'01'),(20,'10')], 1)]
        choices = [combinations(s,g) for _,s,g in rows]
        allocations = [sum(groups, ()) for groups in product(*choices)]
        actual = [a.count((17,'10')) for a in allocations]
        self.assertEqual(bounds(rows, lambda x,o: (x,o)==(17,'10')), (min(actual),max(actual)))
        self.assertEqual(fewest(rows), min(len(set(x for x,_ in a)) for a in allocations))

    def test_loss_reserved_even_if_other_slots_all_gain(self):
        data = {}
        for lane, arch in LANES.items():
            for r in design(arch):
                if group(r) == 'primary':
                    key = lane, r[1], (r[4],r[5],r[6],r[7],r[2])
                    data.setdefault(key, Counter())['EEE'] += 1
                    if r[0] == LOSS:
                        loss = key
        other = next(k for k in data if k != loss)
        data[loss] = Counter(EWW=1, WEE=63)
        data[other] = Counter(WEE=45, EEE=19)
        rows = cells(data)
        self.assertEqual(sorted(len(s) for _,s,_ in rows), [63,64])
        data[loss] = Counter(WEE=63, EEE=1)
        data[other] = Counter(EWW=1, WEE=45, EEE=18)
        with self.assertRaisesRegex(ValueError, 'loss or cell'):
            cells(data)

    def test_primary_generator_lengths(self):
        from pathlib import Path
        import subprocess
        from tempfile import TemporaryDirectory
        from payload_audit import fixture

        seeds = [r[0] for arch in LANES.values() for r in design(arch) if group(r)=='primary']
        self.assertEqual(len(set(seeds)), 20720)
        src = Path(__file__).resolve().parents[2]/'third_party/m110-modem/src'
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'lengths'
            subprocess.run(['g++','-std=c++17','-I',str(src),'-x','c++','-','-o',exe],
                           input="""#include <iostream>
#include "channel/appe_channel.h"
int main() {
    int seed;
    while (std::cin >> seed) {
        appe::Rng rng(seed,13);
        std::cout << 12 + int(rng.uniform()*49) << ' ';
    }
}
""", text=True, check=True)
            output = subprocess.check_output([exe], input=' '.join(map(str,seeds)), text=True)
        self.assertEqual(list(map(int,output.split())), [len(fixture(s))//2 for s in seeds])
