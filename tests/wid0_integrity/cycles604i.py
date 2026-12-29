# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe convergence on frozen 604h correlations without selecting outputs."""
from collections import Counter
from pathlib import Path
import json
import sys

from masks604h import DEST, MANIFEST, bits, cases, closed, encode, image, inputs, np, rake
from marker604d import MARK


def run(root,traces):
    counts = Counter()
    for _,row in cases(image(root,MANIFEST),3,1,3):
        seed = row[0][0]
        words = json.loads((traces/str(seed)).read_text())
        truth = np.array(list(bits(row[1])),int)
        trial = []
        with np.load(DEST/f'{seed}.npz') as z:
            for i,(data,first,word) in enumerate(zip(z['data'],z['first'],words,strict=True)):
                corr,pre,post,state = inputs(data,first,word)
                ref = truth[40*i:40*(i+1)]
                if len(ref)<40 or word[3]<.25:
                    trial.append(word[1])
                    continue
                seen = {tuple(state):0}
                errors = [int(sum(state!=ref))]
                period = 0
                for j in range(1,9):
                    state = closed(rake(corr,pre,encode(state)))
                    if j==1:
                        trial.append(''.join(map(str,state)))
                    errors.append(int(sum(state!=ref)))
                    if tuple(state) in seen:
                        period = j-seen[tuple(state)]
                        break
                    seen[tuple(state)] = j
                counts[errors[0]==0,period,errors[-1]==0]+=1
                if any(errors):
                    print(seed,i,errors,'period',period)
        new = ''.join(trial)
        old = ''.join(w[1] for w in words)
        end = old.find(MARK)
        assert end==len(truth)
        def grade(s):
            return sum(int(a)!=b for a,b in zip(s[:end],truth,strict=True))
        print('payload',seed,grade(old),grade(new),'changed',old!=new,'EOM',end,new.find(MARK))
    print(counts)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
