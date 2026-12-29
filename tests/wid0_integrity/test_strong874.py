# SPDX-License-Identifier: GPL-3.0-or-later
"""Design checks only. No study exports or receiver invocations."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from strong874 import LANES, analyze, bounds, fixture, roster, table


class Strong(unittest.TestCase):
    def setUp(self):
        self.counts = {(a,c):(8,0,0) for a,arch in LANES.items() for c in roster(arch)}
        self.affected = [('arm', (.5,-6,300,2350,-75)), ('arm', (.5,0,300,2700,-75)),
                         ('arm', (1,6,300,2700,-75)), ('x86', (1,0,300,2350,75))]
        for key in self.affected:
            self.counts[key] = (7,1,0)
        # Invented distribution of missing cases, preserving aggregate margins.
        for lane,n in [('arm',12), ('x86',17)]:
            clean = [k for k,v in self.counts.items() if k[0] == lane and v[0] == 8]
            for k in clean[:n]:
                self.counts[k] = (7,0,1)

    def test_bounds(self):
        loc = analyze(self.counts)
        self.assertEqual(set(loc), set(self.affected))
        self.assertEqual(bounds(loc), [(3,4), (2,4), (0,4)])
        self.assertEqual(len({(a,t) for (a,_),(rows,*_) in loc.items() for t,_,_,_ in rows}),25)

    def test_missing_or_shifted(self):
        with self.assertRaises(ValueError):
            analyze(dict(self.counts, unknown=(8,0,0)))
        self.counts.pop(self.affected[1])
        with self.assertRaises(ValueError):
            analyze(self.counts)

    def test_changed_table(self):
        with self.assertRaises(ValueError):
            table('type,snr_db,edited')

    def test_native_lengths(self):
        seeds = [seed for rows,*_ in analyze(self.counts).values() for _,_,seed,_ in rows]
        self.assertEqual(len(set(seeds)), 32)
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
        std::cout << 12 + int(rng.uniform()*49) << std::endl;
    }
}
""", text=True, check=True)
            output = subprocess.check_output([exe], input=' '.join(map(str,seeds)), text=True)
        self.assertEqual(list(map(int,output.split())), [len(fixture(s))//2 for s in seeds])
