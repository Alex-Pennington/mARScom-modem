"""Phase 2. Complex two-path fading, coherent BPSK, paired receivers."""
import cmath
import json
import math
from pathlib import Path
from random import Random
import sys

N = 65536
STEP = 20
RATE = 2000
TONES = 64
BASE = 202612220000


def cases():
    for d in (1, 2, 4, 10):
        for fd10 in (5, 10, 15, 50):
            for db in (4, 10, 16, 20):
                for rep in range(8):
                    seed = BASE + d*100000 + fd10*1000 + db*10 + rep
                    yield f"d{d}/f{fd10}/s{db}/r{rep}", seed, d, fd10, db


def gaussian(r):
    return cmath.rect(math.sqrt(-2*math.log(1-r())), math.tau*r())


def path(seed, fd10, size):
    # Single Gaussian component per path. E|g|^2 = 1/2, width 2 sigma.
    r = Random(seed).random
    coeff = [gaussian(r)/(2*math.sqrt(TONES)) for _ in range(TONES)]
    step = [cmath.rect(1, math.tau*gaussian(r).real*(fd10/20)*STEP/RATE)
            for _ in coeff]
    out = []
    left = sum(coeff)
    for _ in range(0, size, STEP):
        coeff = [x*y for x, y in zip(coeff, step)]
        right = sum(coeff)
        slope = (right-left)/STEP
        out.extend(left+i*slope for i in range(STEP))
        left = right
    return out


def data(seed, d, fd10, db, n):
    size = n+6*d
    bits = Random(4*seed).random
    noise = Random(4*seed+1).random
    x = [1 if bits() >= .5 else -1 for _ in range(size)]
    a = path(4*seed+2, fd10, size)
    b = path(4*seed+3, fd10, size)
    n0 = 10**(-db/10)
    scale = math.sqrt(n0/2)
    y = [a[i]*x[i]+b[i]*(x[i-d] if i >= d else 0)+scale*gaussian(noise)
         for i in range(size)]
    return x, a, b, y, n0


def weights(a, b, loading):
    # Five received samples, y[k-2D] through y[k+2D]. Solve the
    # Hermitian tridiagonal normal equations for direct (w @ y) weights.
    diag = abs(a)**2 + abs(b)**2 + loading
    upper = b*a.conjugate()
    lower = upper.conjugate()
    rhs = [0j, 0j, a.conjugate(), b.conjugate(), 0j]
    pivots = [diag]
    for i in range(1, 5):
        factor = lower/pivots[-1]
        pivots.append(diag-factor*upper)
        rhs[i] -= factor*rhs[i-1]
    rhs[4] /= pivots[4]
    for i in range(3, -1, -1):
        rhs[i] = (rhs[i]-upper*rhs[i+1])/pivots[i]
    return rhs


def decide(z):
    if not math.isfinite(z.real):
        raise ArithmeticError("non-finite decision")
    return 1 if z.real >= 0 else -1


def simulate(seed, d, fd10, db, n=N):
    x, a, b, y, n0 = data(seed, d, fd10, db, n)
    start = 3*d
    past = x[start-d:start]
    raw = zf = mmse = dfe = genie = propagated = rescued = longest = run = 0
    for k in range(start, start+n, STEP):
        h, g = a[k], b[k]
        u0,u1,u2,u3,u4 = weights(h, g, 0)
        v0,v1,v2,v3,v4 = weights(h, g, n0)
        c = h.conjugate()
        for i in range(k, min(k+STEP, start+n)):
            p,q,r,s,t = y[i-2*d],y[i-d],y[i],y[i+d],y[i+2*d]
            bit = x[i]
            raw += decide(c*r) != bit
            zf += decide(u0*p+u1*q+u2*r+u3*s+u4*t) != bit
            mmse += decide(v0*p+v1*q+v2*r+v3*s+v4*t) != bit
            j = (i-start) % d
            past[j] = decide(c*(r-g*past[j]))
            bad = past[j] != bit
            oracle = decide(c*(r-g*x[i-d])) != bit
            genie += oracle
            dfe += bad
            propagated += bad and not oracle
            rescued += oracle and not bad
            run = run+1 if bad else 0
            longest = max(longest, run)
    return dict(seed=seed, delay=d, fd10=fd10, db=db, bits=n, raw=raw, zf=zf,
                mmse=mmse, dfe=dfe, genie=genie, propagated=propagated,
                rescued=rescued, longest=longest)


def encode(row):
    return (json.dumps(row, sort_keys=True, separators=(',', ':'))+'\n').encode()


if __name__ == '__main__':
    task, seed, out = sys.argv[1:]
    _, expected, *params = next(c for c in cases() if c[0] == task)
    if int(seed) != expected:
        raise ValueError("task and seed disagree")
    result = simulate(expected, *params)
    with (Path(out)/'result.json').open('xb') as f:
        f.write(encode(result))

