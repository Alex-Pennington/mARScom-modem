# SPDX-License-Identifier: GPL-3.0-or-later
"""History-only predictive uncertainty calibration on earlier agreed words.

This is a fixed-lock, archived synthetic diagnostic. The previously disputed
B4/B5 words, their rivals and their labels are not loaded for scoring. The
native replay is used only to reconstruct observation geometry/digest of
earlier words. All fits use observable three-pass agreement. A held-out
word's agreement is conditional evidence, not an independent truth label.
"""
from dataclasses import replace
from time import process_time
from types import SimpleNamespace
import numpy as np
from scipy.linalg import solve
from kernel547 import stock, root, passes, times
from geometry546 import replay
from operator554 import Physical
from realnoise554 import Noise
from transfer554 import vector, complexvec

# Freeze support and numerical tolerance before any held-out residual.
GUARD = 192
BIT_DIRECTIONS = (3, 12, 21, 30)
TOL = 1e-9
CHECK_N = 24
CASES = ((5350501, (1, 2, 3)), (5411503, (2, 3, 4)))


def features(t, n):
    x = (t + 1) * (1280 / 4800) * np.pi * .5
    cols = [np.exp(-x*x/2)]
    for j in range(1, n):
        cols.append(cols[-1] * x / np.sqrt(j))
    return np.column_stack(cols)


def basis_order():
    t = np.linspace(-5.25, 1.25, 401)
    x = (t + 1) * (1280 / 4800) * np.pi * .5
    expected = np.exp(-.5 * (x[:, None] - x)**2)
    for n in range(12, CHECK_N + 1):
        B = features(t, n)
        err = np.max(abs(B @ B.T - expected))
        if n == 12:
            print('basis12 Gram max error', format(err, '.8g'), flush=True)
        if err <= TOL:
            print('frozen basis order/max error', n, format(err, '.8g'), flush=True)
            return n
    raise AssertionError('basis insufficient')


def record(seed, block, relative, freq, order):
    z = stock.grid(seed, block, root, 'stock')
    words = passes(seed, block, root, 'stock')
    assert len(set(words)) == 1 and z.lag < 0
    w = words[0]
    p = SimpleNamespace(seed=seed, block=block, z=z, before=w, after=w)
    # replay() internally regenerates the synthetic reference to verify
    # input digest and coordinates. No returned clean, reference, noise
    # amplitude or disputed-word waveform enters the model.
    x, _, _, _, cf, t = replay(p)
    if freq is None:
        freq = cf
    rot = np.exp(-2j*np.pi*(freq-cf)*(times(z)+relative)*1280/4800)
    op = Physical(p,z,x.shape[1],t[1],cf,rot,relative=relative)
    y = z.y[1] * rot
    keep = (z.start+np.arange(len(y)) >= GUARD) & (z.start+np.arange(len(y)) < 2560-GUARD)
    noise = Noise(t[1],cf,rot)
    # 24-column-per-path check is deterministic waveform geometry only.
    op.basis = features(op.time,CHECK_N)
    Xcheck = op.columns(w,image=True)
    columns = (np.arange(4)[:,None]*CHECK_N+np.arange(order)).ravel()
    extra = (np.arange(4)[:,None]*CHECK_N+np.arange(order,CHECK_N)).ravel()
    extra_ratio = np.linalg.norm(Xcheck[keep][:,extra])/np.linalg.norm(Xcheck[keep][:,columns])
    print(seed,block,'new basis tail/design norm',format(extra_ratio,'.5g'),'observations',int(keep.sum()),flush=True)
    assert extra_ratio <= 1e-4
    X = Xcheck[:,columns]
    # Fixed order for all subsequent contrasts, not adapted to held outcomes.
    op.basis = features(op.time,order)
    return SimpleNamespace(z=z,y=y,w=w,op=op,noise=noise,keep=keep,
            X=X,freq=freq,coords=t[1],relative=relative)


def helper(rec,A):
    # Exactly the per-digit real covariance training convention of 554:
    # H_data = .5 A^T R_local^-1 A. Use the actual training map for the
    # more complete noise propagation; do not assume digit independence.
    n = len(rec.y)
    X = vector(A)
    T = np.zeros((X.shape[1],2*n))
    digit=(rec.z.start+np.arange(n))//64
    for j in np.unique(digit[rec.keep]):
        use=np.flatnonzero((digit==j)&rec.keep)
        rows=np.r_[use,use+n]
        T[:,rows] = .5*solve(rec.noise.cov(use),X[rows],assume_a='pos').T
    return T, T @ X, T @ vector(rec.y)


def quadratic_scale(rec):
    # The nearest historical word alone calibrates both arms' scale/power.
    op = rec.op
    saved = op.basis
    op.basis = np.polynomial.legendre.legvander(op.time-rec.relative,2)
    A = op.columns(rec.w,image=True)
    op.basis = saved
    T,H,rhs=helper(rec,A)
    beta = solve(H,rhs,assume_a='pos')
    residual=rec.y-A@beta
    n=len(rec.y)
    digit=(rec.z.start+np.arange(n))//64
    s=0.
    for j in np.unique(digit[rec.keep]):
        take=np.flatnonzero((digit==j)&rec.keep)
        e=vector(residual[take])
        s += .5*e@solve(rec.noise.cov(take),e,assume_a='pos')
    scale=s/(rec.keep.sum()-6)
    B=np.polynomial.legendre.legvander(op.gridtime-rec.relative,2)
    gain=B@complexvec(beta).reshape(2,3).T
    power=np.mean(abs(gain[rec.keep])**2)
    assert scale>0 and power>0
    return scale, power


def noise_variance(noise, v):
    # Exact finite FIR-supported covariance of a fixed direction without
    # forming the full dense matrix. Q^T rotates real vectors to the
    # stationary unrotated coordinates. Same .0005 diagonal load as 554.
    a=complexvec(v)*noise.phase.conj()
    u=np.column_stack([a.real,a.imag])
    s=np.einsum('ia,ab,ib->',u,noise.c[0],u)
    for k,c in enumerate(noise.c[1:-1],1):
        if k>=len(u):
            break
        s += 2*np.einsum('ia,ab,ib->',u[k:],c,u[:-k])
    return s + .0005*(v@v)


def verify_noise(rec):
    n=len(rec.y)
    use=np.array([100,101,103,115,159,297,401,601])
    v=np.random.default_rng(558).normal(size=2*len(use))
    full=np.zeros(2*n)
    full[np.r_[use,use+n]]=v
    got=noise_variance(rec.noise,full)
    want=v@rec.noise.cov(use)@v
    np.testing.assert_allclose(got,want,rtol=0,atol=1e-10)


def train(recs, scale, power):
    normals=[helper(r,r.X) for r in recs]
    H=sum((x[1] for x in normals)) + scale/power*np.eye(recs[0].X.shape[1])
    rhs=sum(x[2] for x in normals)
    beta=solve(H,rhs,assume_a='pos')
    return normals,H,beta


def normalize(x,keep):
    v=vector(x*keep)
    length=np.linalg.norm(v)
    assert length>1e-9
    return v/length


def directions(rec, beta):
    # Four fixed synthetic bit contrasts. The geometry and decoded agreed
    # word are known; direction amplitude/phase comes only from history.
    # This is not candidate selection. Four additionally fixed broad
    # signal directions test predicted amplitude/phase.
    X=rec.X
    for bit in BIT_DIRECTIONS:
        other=rec.op.columns(rec.w^(1<<bit),image=True)
        yield 'bit'+str(bit),normalize((X-other)@beta,rec.keep)
    x=X@beta
    n=rec.z.start+np.arange(len(x))
    for j in range(4):
        use=rec.keep & (n//640==j)
        yield 'span'+str(j),normalize(x*1j,use)


def evaluate(recs, held, fit, projections, scale, power):
    normals,H,beta=fit
    A=vector(held.X)
    err=vector(held.y)-A@beta
    result=[]
    for name,v in projections:
        E=A.T@v
        x=solve(H,E,assume_a='pos')
        # X_test - K X_train prior contribution; exact propagated noise
        # from each history word. Guard verifies no FIR cross-word support.
        coeff=[T.T@x for T,_,_ in normals]
        B=E-sum(vector(r.X).T@c for r,c in zip(recs,coeff))
        gain=.5*power*(B@B)
        noise0=scale*noise_variance(held.noise,v)
        noise_hist=scale*sum(noise_variance(r.noise,c) for r,c in zip(recs,coeff))
        var=noise0+noise_hist+gain
        approx=noise0+.5*scale*(E@x)
        e=float(v@err)
        assert var>0 and approx>0
        result.append([e,var,approx,noise0,noise_hist,gain])
        print(name,'error,SD,normalized,local-SD,noise/fit/prior fractions',
              np.round([e,np.sqrt(var),e/np.sqrt(var),np.sqrt(approx),
                        noise0/var,noise_hist/var,gain/var],5).tolist(),flush=True)
    a=np.asarray(result);e,var=a[:,0],a[:,1]
    rms=np.sqrt(np.mean(e*e))
    z2=np.mean(e*e/var)
    nll=.5*np.mean(np.log(var)+e*e/var)
    print('projection RMS, mean z^2, mean nll',np.round([rms,z2,nll],6).tolist(),flush=True)
    return np.array([rms,z2,nll])


def run():
    order=basis_order()
    for seed,words in CASES:
        start=process_time()
        freq=None
        r=[]
        for b,relative in zip(words,(-4,-2,0)):
            q=record(seed,b,relative,freq,order)
            freq=q.freq
            r.append(q)
        for a,b in zip(r,r[1:]):
            gap=np.floor(b.coords[b.keep][0])-np.floor(a.coords[a.keep][-1])
            assert gap>546, gap
        for x in r:
            verify_noise(x)
        scale,power=quadratic_scale(r[1])
        print(seed,'history-only scale,power,carrier',scale,power,freq,flush=True)
        # Exactly the same fixed projections for both fits. Contrast
        # directions freeze using two-word history, never the held residual.
        two=train(r[:2],scale,power)
        pro=list(directions(r[2],two[-1]))
        one=train(r[1:2],scale,power)
        scores=[]
        for label,rr,fit in [('one',r[1:2],one),('two',r[:2],two)]:
            print(seed,label,flush=True)
            scores.append(evaluate(rr,r[2],fit,pro,scale,power))
        a,b=scores
        # Diagnostic criterion only; both words must satisfy this before
        # touching previous disputed targets, not an acceptance gate.
        passes_check=bool(b[0]<=a[0] and .5<=b[1]<=2 and b[2]<=a[2])
        print(seed,'supports updated predictor',passes_check,'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
