# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile the actual CW46 decision with synthetic observations only."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase

from cw46 import HERE, timing


class Split(TestCase):
    def test_end(self):
        self.assertEqual(timing('ends 100 200 200 200 0 0 0 0'), (100, 200))
        for s in ('100 100 100 100', '100 200 201 200', '100 200 200 100'):
            with self.assertRaises(ValueError):
                timing('ends '+s+' 0 0 0 0')

    def test_release(self):
        with TemporaryDirectory() as temp:
            exe = Path(temp)/'decision'
            subprocess.run(['g++', '-std=c++17', '-I'+str(HERE), '-x', 'c++', '-', '-o', exe],
                           input=HARNESS, text=True, check=True, timeout=20)
            subprocess.run([exe], check=True, timeout=5)


HARNESS = r"""
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <vector>
using std::size_t;
#include "cw06_trace.inc"
constexpr uint32_t kEOM = 0x4b65a5b2;
struct RxResult {
    struct { bool checksum_ok=true; int raw=17,waveform=0,interleaver=1,constraint=7; } wid;
    bool acquired=true,payload_attempted=true,eom=false,end_by_input=false;
    long end_sym=100,eom_bit=-1;
    int blocks_decoded=2,walsh_alt_blocks=0;
    double end_sample=0,reencode_agree=0,probe_quality=0;
    std::vector<uint8_t> bytes = std::vector<uint8_t>(10);
};
struct Cw06Trial { RxResult decoded; int windows=40,hits=40; };
struct Harness {
    bool cw28_active=true,aligned=true;
    bool cw28_aligned() const { return aligned; }
    std::vector<int> y_ = std::vector<int>(200);
    double spos(double x) const { return x; }
#include "cw46_split.inc"
};
int main() {
    RxResult stock;
    Harness h;
    Cw06Trial arms[2];
    arms[1].windows=arms[1].hits=20;
    cw06_words={{0,1,false,false,0,0,0},{0,1,false,false,0,0,0},{0,.1,true,true,1,2,2}};
    for (int i=0; i<2; ++i) {
        auto& a=arms[i].decoded;
        a.eom=true; a.eom_bit=112; a.bytes.resize(14); a.blocks_decoded=4; a.end_sym=200;
        for (auto v : {0LL,0LL,0x4bLL,0x65a5b20000LL})
            cw06_words.push_back({i+1,1,false,false,v,v,v});
    }
    auto accepts=[&](){return h.cw46_split(stock, arms).eom;};
    assert(accepts());
    for (size_t k=3; k<11; ++k) {
        auto& w=cw06_words[k];
        for (auto p : {&w.first,&w.second,&w.last})
            for (int i=0;i<40;i++) {
                *p ^= 1LL<<i; assert(!accepts()); *p ^= 1LL<<i;
            }
    }
    for (auto& arm : arms) {
        auto& x=arm.decoded;
        x.end_by_input=true; assert(!accepts()); x.end_by_input=false;
        --x.end_sym; assert(!accepts()); ++x.end_sym;
        --x.blocks_decoded; assert(!accepts()); ++x.blocks_decoded;
        --x.eom_bit; assert(!accepts()); ++x.eom_bit;
        x.bytes[12]=1; assert(!accepts()); x.bytes[12]=0;
        arm.hits=0; assert(!accepts()); arm.hits=arm.windows;
    }
    stock.end_sym=200; assert(!accepts()); stock.end_sym=100;
    h.cw28_active=false; assert(!accepts()); h.cw28_active=true;
    h.aligned=false; assert(!accepts()); h.aligned=true;
    h.y_.pop_back(); assert(!accepts()); h.y_.push_back(0);
    assert(accepts());
    for (int k : {0,3,7}) {
        auto& w=cw06_words[k];
        w.first=w.second=w.last=0x4b65a5b200LL;
    }
    for (auto p : {&stock,&arms[0].decoded,&arms[1].decoded})
        for (int i=0; i<4; ++i) p->bytes[i]=uint8_t(kEOM>>(24-8*i));
    assert(!accepts());
}
"""
