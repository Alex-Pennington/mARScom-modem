# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc control for shared-gain sensitivity, conditional on existing lists.
Eight independent innovations per block, fixed timing and fades. No decoding.
"""
from lock538 import np, build, generate, parts, models, CASES, root, sample
from cov538 import response, covariance, band, factor, real, solve
from rank538 import design, held, unpack, word
from time import process_time

# Explore whether the largest (most stable) loading which corrected 5310204
# block 3 improves both-clock agreement on new noise. Fail on any loss.
def pick(m,w,undo,ch):
    x = design(w)
    y = real(m.y[1],undo)
    a = real((m.bank*held(m,4)[:,1]).sum(2).reshape(160,-1),undo)
    chosen = []
    for L in (None,ch):
        b = solve(L,a)
        r = solve(L,y[None])[0]
        v = 2*x@(b@r)-((x@(b@b.T))*x).sum(1)
        k = v.argmax()
        np.testing.assert_allclose(v[k],r@r-np.linalg.norm(r-x[k]@b)**2,
                                   rtol=0,atol=1e-8)
        chosen.append(w[k])
    return np.array(chosen)


def main():
    build()
    h = generate(['impulse'])[1][0]
    for case in CASES:
        s = case[0]
        ref = unpack((root/str(s)/'reference').read_text())
        for i,z,clean,_,pos,f,scale,_,phase,freq in parts(*case):
            if (s,i)==(5370503,4):
                continue  # No correct candidate. Never augment a test list.
            trial = [(5310204,3),(5310204,4),(5370503,3),(5360503,2)].index((s,i))
            start = 5381201+10*trial
            truth = word(ref[40*i:40*i+40])
            kernel,undo,times = response(h,pos,f,len(clean))
            ch = factor(band(covariance(kernel),len(clean)),.1)
            draws = generate(range(start,start+8))[1]
            signals = [clean+scale*sample(v,f,times) for v in draws]
            scores = []
            for m,w,_ in models(s,i,z,phase,freq):
                t = process_time()
                winners = []
                for y in signals:
                    m.y = np.tile(y,(3,1))
                    winners.append(pick(m,w,undo,ch))
                scores.append(winners)
                print('side CPU',round(process_time()-t,3),flush=True)
            # Only now compare to reference. Never return a payload.
            a,b = np.array(scores)
            match = a==b
            ok = match&(a==truth)
            wrong = match&(a!=truth)
            print(s,i,start,'exact',ok.sum(0),'both wrong same',wrong.sum(0),
                  'disagree',(~match).sum(0),'gain/loss',
                  int((~ok[:,0]&ok[:,1]).sum()),int((ok[:,0]&~ok[:,1]).sum()),
                  'new wrong consensus',int((~wrong[:,0]&wrong[:,1]).sum()),flush=True)


if __name__=='__main__':
    main()
