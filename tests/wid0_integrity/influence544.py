# SPDX-License-Identifier: GPL-3.0-or-later
"""Does one reversing native segment deletion identify harmful recovery?
Require a sign reversal on every worsening and none on beneficial changes.
Separate partial corrections, delivered outcomes and incomplete prefixes.
Never gate a decision with this retrospective check.
"""
from native544 import quality, stock, root, json, np, reference, sha256
from scan544 import ARCHIVE


def changes():
    for s in ARCHIVE:
        p = root/str(s)
        spec,_,_,sha,[record] = json.loads((p/'receiver').read_text())
        if not record[6]:
            continue
        assert spec[8]!='null' and sha==sha256((p/'audio').read_bytes()).hexdigest()
        changed = 0
        for i in range(record[4]):
            _,(first,refined,final) = stock.block(s,i)
            if refined==final:
                continue
            changed += 1
            if (i+1)*40>4*len((p/'reference').read_text()):
                continue
            z = stock.grid(s,i,root,'stock')
            gap = 1000*(quality(z,final)-quality(z,refined))
            assert gap[0]>0
            yield s,i,bool(record[2]),refined,final,gap
        assert changed==record[6]


if __name__=='__main__':
    rows = list(changes())
    for s,i,delivered,a,b,gap in rows:
        truth = reference(s,i)
        errors = [int(w^truth).bit_count() for w in (a,b)]
        print(s,i,delivered,errors,np.round([gap[0],gap[1:].min(),gap[1:].max()],4),
              'reversals',np.flatnonzero(gap[1:]<0))
