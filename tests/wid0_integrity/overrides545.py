# SPDX-License-Identifier: GPL-3.0-or-later
"""Can independent adjacent gain fits separate native override directions?
Freeze the two received words. No proposed change or actual delivery edit.
Require correct signs in both directions on every delivered comparison.
"""
from influence544 import changes, stock, root, np, reference


def cross(z,w,side):
    # Pair consecutive segments, train on the same parity in all 13 pairs.
    # Trim a guard from the training edge that touches each test segment.
    # Other test segments must not contribute to timing selection either.
    x = stock.matrix(z,w).reshape(26,96,2)
    y = z.y.T.reshape(26,96,3)
    keep = slice(z.guard,96-z.guard)
    a,b = x[side::2,keep],y[side::2,keep]
    coeff = []
    for u,v in zip(a,b):
        g,_,rank,_ = np.linalg.lstsq(u,v,rcond=None)
        assert rank==2
        coeff.append(g)
    def residual(x,y):
        return (abs(y-x@coeff)**2).sum((0,1))/(abs(y)**2).sum((0,1))
    timing = residual(a,b).argmin()
    loss = residual(x[1-side::2],y[1-side::2])
    return timing,loss[timing]


def audit():
    for s,i,eom,a,b,gap in changes():
        z = stock.grid(s,i,root,'stock')
        assert z.step==96 and z.y.shape==(3,2496)
        native = np.array([stock.fit(z,stock.matrix(z,w)) for w in (a,b)])
        np.testing.assert_allclose(1000*np.diff(native.max(1))[0],gap[0],atol=1e-7)
        crossed = np.array([[cross(z,w,side) for w in (a,b)] for side in (0,1)])
        gains = 1000*(crossed[:,0,1]-crossed[:,1,1])
        truth = reference(s,i)
        errors = [int(w^truth).bit_count() for w in (a,b)]
        direction = np.sign(errors[0]-errors[1])
        print(s,i,eom,errors,'native timing',native.argmax(1)-1,
              'fixed gains',np.round(1000*(native[1]-native[0]),5),
              'training timing',crossed[:,:,0].astype(int).tolist(),
              'even/odd trained gains',np.round(gains,5),
              'both correct signs',bool(np.all(gains*direction>0)),flush=True)


if __name__=='__main__':
    audit()
