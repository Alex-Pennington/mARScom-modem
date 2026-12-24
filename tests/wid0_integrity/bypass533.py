# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc alternate-boundary ablation. Each choice is rescored against
both passes. Receiver decisions precede payload checks. No EOM editing."""
from replay533 import ROOT, collect, block, replay, lag531, map529, patch, word, np, json, outcome
from regret532 import decide
from trace529 import unpack
from project532 import project


def audit(seed,lag):
    p = ROOT/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    assert all(stock[:3])
    choices = []
    for i in range(stock[3]//40):
        meta,(first,refined,final) = block(seed,i)
        if first!=refined and refined==final and meta[1]==0 and .25<=meta[5]<.32 and not meta[6]:
            choices.append(i)
    if len(choices)!=1:
        print(seed,'targets',len(choices))
        return
    i = choices[0]
    prefix = collect(seed,lag,stock)
    with patch.object(map529,'root',lag531.dest):
        z = map529.grid(seed,prefix.name,i)
    assert z.lag==lag
    meta,originals=block(seed,i)
    pick,ok,regret,gap,margin,joint=decide(z,originals,[])
    accepted=bool(ok and joint.all())
    final=replay(seed,stock,{i:pick}) if accepted else stock
    ref=(p/'reference').read_text()
    truth=word(unpack(ref)[40*i:40*i+40])
    candidates=[project(z,j) for j in range(3)]
    print(seed,i,'quality, alt',meta[5:7],'lag',lag,'present',
          [truth in pool for pool,_,_ in candidates],
          'errors',[(w^truth).bit_count() for w in (*originals,pick)],
          'joint',joint,'margins',np.round(margin*1000,3),'accepted',accepted,
          'end',final[3],outcome(final,ref,t[8]),flush=True)


if __name__=='__main__':
    for lag in (8,10):
        audit(5330301,lag)
