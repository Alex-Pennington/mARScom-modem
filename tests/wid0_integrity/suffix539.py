# SPDX-License-Identifier: GPL-3.0-or-later
"""Check what follows the newly confirmed 5370505 word. Keep all vetoes."""
import json
from challenge539 import ROOT, grid, read, estimate, BANDS, decision, block
from mix535 import outcome, probe


def main():
    s = 5370505
    p = ROOT/str(s)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    assert not stock[2] and stock[4]==2
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    choices = {}
    for i in (1,2):
        z = grid(s,i,ROOT,'stock')
        base = block(s,i)[1]
        _,w,status = decision(z,base,BANDS[b],d,r.frequency)
        assert status=='accepted'
        if w!=base[2]:
            choices[i] = w
    assert list(choices)==[2]
    out,why = probe(s,stock,choices)
    print('EOM',out[2],'endpoint',out[3],'blocks',out[4],'reason',why,
          'outcome',outcome(out,(p/'reference').read_text(),t[8]),flush=True)


if __name__=='__main__':
    main()
