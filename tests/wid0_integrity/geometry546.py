# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare bit direction, coded positions and exact synthetic pair evidence.
Use only for retrospective diagnostics. Preserve real TX scale and lock.
"""
from scipy.signal import correlate
from delivered538 import OUT, prepare, sha256, subprocess, os, word, unpack
from channel542 import sample, recover, generate
from transfer546 import pairs, root, json, np, reference, digits, bits


def replay(p):
    path = root/str(p.seed)
    t,order,noise,digest,_ = json.loads((path/'receiver').read_text())
    assert t[6:9]==[450,2550,'dual']
    n = (path/'audio').stat().st_size//8
    truth = reference(p.seed,p.block)
    words = [truth,p.before,p.after]
    def pack(w):
        data = np.packbits(np.roll(bits(w),6)).tobytes()
        assert word(unpack(data.hex()))==w
        return data
    args = [OUT/'probe',t[0],'short',*t[1:9],p.block,order,'unused','unused']
    env = dict(os.environ,PAYLOAD524=str(p.seed),NOISE526=str(noise))
    buf = subprocess.check_output(list(map(str,args)),input=b''.join(map(pack,words)),env=env)
    a = np.frombuffer(buf,'f8')
    assert sha256(a[:n]).hexdigest()==digest
    white = a[n:2*n]-a[2*n:3*n]
    sd = np.sqrt(a[5*n])
    original = a[3*n:5*n].view('c16')
    raw = a[5*n+1:].reshape(4,3*n)
    np.testing.assert_array_equal(raw[0],raw[1])
    np.testing.assert_array_equal(raw[0,:n],a[2*n:3*n])
    x = raw[1:,:n]
    filtered = raw[1:,n:].copy().view('c16')
    signal = abs(p.z.y[1])**2
    comb = np.zeros(2*len(signal)-1)
    comb[::2] = signal-signal.mean()
    start = correlate(abs(original)**2,comb,mode='valid').argmax()
    pos,f = recover(original,p.z.y[1],start)
    coords = pos+2*np.arange(len(signal))+np.arange(-1,2)[:,None]
    np.testing.assert_allclose(sample(original,f,coords),p.z.y,rtol=0,atol=1e-8)
    grids = np.stack([sample(row,f,coords) for row in filtered])
    raw_noise,base = generate([noise])
    np.testing.assert_allclose(sd*raw_noise[0,:n],white,atol=1e-11,rtol=0)
    np.testing.assert_allclose(grids[0]+sd*sample(base[0],f,coords),p.z.y,atol=1e-8,rtol=0)
    return x,white,sd,grids,f,coords


def advantage(x,y):
    return abs(y-x[1])**2-abs(y-x[2])**2


def audit(p):
    x,white,sd,g,_,_ = replay(p)
    truth = reference(p.seed,p.block)
    coded = digits(np.stack([bits(w) for w in (truth,p.before,p.after)]))
    wrong = (coded[1:]!=coded[0]).sum(1)
    v = [advantage(x,a).sum()/(2*sd**2) for a in (x[0],x[0]+white)]
    sigma = np.linalg.norm(x[1]-x[2])/sd
    print(p.seed,'bit',p.errors(),'coded',wrong,'white clean,observed,SD',np.round([*v,sigma],3))
    energy = np.vdot(p.z.y[1],p.z.y[1]).real
    for name,y in [('clean',g[0]),('observed',p.z.y)]:
        delta = advantage(g,y)*1000/energy
        masks = [np.ones_like(p.different),p.different,
                 *((p.segment%2!=side)&p.different for side in (0,1))]
        totals = np.stack([delta[:,m].sum(1) for m in masks])
        np.testing.assert_allclose(totals[1],totals[2:].sum(0),atol=1e-9)
        print(name,'full, unequal, odd, even. Center and timing extrema',
              np.round(totals[:,1],3),np.round([totals[2:].min(),totals[2:].max()],3),flush=True)


if __name__=='__main__':
    prepare()
    for pair in pairs():
        audit(pair)
