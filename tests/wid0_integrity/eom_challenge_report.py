# SPDX-License-Identifier: GPL-3.0-or-later
from eom_challenge import challenge,Counter,json,Path,concurrent
from eom_report import spot,build_native,comb,sha256
def audit():
    build_native()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(spot,list(challenge())[:432:16]))
    print('27 native comparisons passed')
def report():
    path=Path('eom472.jsonl')
    rows=list(map(json.loads,path.open()))
    assert [r[0] for r in rows]==[t[:-1] for t in challenge()]
    assert len(rows)==684 and len(set(r[0][0] for r in rows))==684
    print(sha256(path.read_bytes()).hexdigest())
    for g in (rows[:432],rows[432:540],rows[540:636],rows[636:],rows):
        print(len(g),Counter(row[1] for row in g))
        w=sum(r[1][0]!='E' and r[1][4]=='E' for r in g)
        l=sum(r[1][0]=='E' and r[1][4]!='E' for r in g)
        print('D gains losses sign p',w,l,min(1,2*sum(comb(w+l,j) for j in range(min(w,l)+1))/2**(w+l)))
    for row in rows:
        if row[2]!='same' or len(set(row[1]))>1:print(row)
    print(Counter((label,s,d) for t,c,k,label,s,d in rows if label!='-'))
if __name__=='__main__':audit();report()
