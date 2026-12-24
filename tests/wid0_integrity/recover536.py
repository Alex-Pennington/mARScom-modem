# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate only the eight synthetic records needed for the temporal gain test."""
from hashlib import sha256
from capture530 import capture
from mix535 import ROOT, json, entry, freeze, translate, probe, word, unpack
from rank535 import quadratic
from delay531 import profile

CASES = (
    # payload, channel, noise, sign, delay ms, second tap dB, edges, stop/count
    (5350503,5350310,5350603,-1,1,0,450,2550,5),
    (5302203,5302106,5302303,1,1,6,300,2700,2),
    (5300401,5300301,5300501,1,1,0,450,2550,1),
    (5350502,5350294,5350602,-1,2,0,450,2550,1),
    (5310204,5310054,5310304,-1,1,0,450,2550,3),
    (5320602,5320224,5320702,-1,1,0,450,2550,6),
    (5350501,5350095,5350601,1,1,0,450,2550,10),
    (5351501,5351085,5351601,1,1,0,450,2550,13),
)


def restore():
    for seed,ch,noise,sign,ms,power,lo,hi,count in CASES:
        capture([ch,-3,75*sign,20*sign,ms,power,lo,hi,'dual','0'],1,seed,noise)
        p = ROOT/str(seed)
        _,_,_,digest,[stock] = json.loads((p/'receiver').read_text())
        assert sha256((p/'audio').read_bytes()).hexdigest()==digest
        assert stock[4]==count
        if seed in (5351501,5320602):
            profile(seed)
        if seed==5350502:
            r,band,pair,ds = entry(seed,stock)
            z,words = freeze(seed,1,r,band,pair)
            picks = [int(words[quadratic(translate(z,band,r.frequency,d),words)[:,1].argmax()]) for d in ds]
            assert len(set(picks))==1
            out,why = probe(seed,stock,{1:picks[0]})
            assert why=='no EOM' and out[4]==5
            assert picks[0]==word(unpack((p/'reference').read_text())[40:80])


if __name__=='__main__':
    restore()
