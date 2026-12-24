# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Separate candidate omission from waveform misranking.
Labelled interventions are excluded from endpoint inference.
"""
import numpy as np
from phase537 import WORK, root, grid, freeze, read, BANDS
from drift537 import measure, warped
from refit536 import word, unpack, held, fixed, quadratic, refits
from project532 import project
from mix535 import json, probe, outcome


def audit():
    s = 5370503
    case = (s,2,(3,4),None)
    phase = freeze(case)
    fits = measure(case,phase)
    r = read(s)
    z = grid(s,4,root,'stock')
    projected = []
    for side,f in enumerate(fits):
        data = np.load(WORK/f'reverse_{s}_4_{side}.npz')
        m = warped(z,BANDS[phase['band']],r.frequency,phase['delay'],
                   f['ratio'],f['offsets']['4'])
        # Project without reference bits, matching each observation's time.
        for j in range(3):
            q = warped(z,BANDS[phase['band']],r.frequency,phase['delay'],
                       f['ratio'],f['offsets']['4']+(j-1)/f['ratio'])
            projected.append(project(q,j)[0])
    p = root/str(s)
    ref = (p/'reference').read_text()
    truth = word(unpack(ref)[160:200])
    extra = np.setdiff1d(np.unique(np.concatenate(projected)),data['words'])
    print('extra',len(extra),'nearest',min(int(w^truth).bit_count() for w in extra),
          'truth projected',truth in extra,flush=True)
    # Include truth only as an oracle, always compare against all genuine rivals.
    test = np.r_[extra[extra!=truth],truth]
    for side,f in enumerate(fits):
        data = np.load(WORK/f'reverse_{s}_4_{side}.npz')
        assert truth not in data['words']
        m = warped(z,BANDS[phase['band']],r.frequency,phase['delay'],
                   f['ratio'],f['offsets']['4'])
        v = np.column_stack([fixed(m,test,held(m,4))[:,1],
                             quadratic(m,test)[:,1],refits(m,test,4)[:,1]])
        for name,rivals in [('original',data['scores']),('expanded',np.vstack([data['scores'],v[:-1]]))]:
            print(side,name,'oracle rank',1+(rivals>v[-1]+1e-10).sum(0),
                  'gap',np.round(1000*(v[-1]-rivals.max(0)),3),flush=True)
    stock = json.loads((p/'receiver').read_text())[4][0]
    first = np.load(WORK/f'reverse_{s}_3_0.npz')
    pick = int(first['words'][first['scores'][:,2].argmax()])
    for edits in ({4:truth},{3:pick,4:truth}):
        out,why = probe(s,stock,edits)
        label,errors = outcome(out,ref,'dual')
        print('oracle stop',len(edits),label,out[3],why,
              [(j,n) for j,n in enumerate(errors) if n],flush=True)


if __name__=='__main__':
    audit()
