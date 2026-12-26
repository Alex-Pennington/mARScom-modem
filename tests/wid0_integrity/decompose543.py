# SPDX-License-Identifier: GPL-3.0-or-later
"""Labelled fixed-pair diagnostics. Compare training and test swaps
at constant observed energy. Refit after removing the interval everywhere.
"""
from types import SimpleNamespace
import subprocess
from freeze543 import OUT, CASES, closest, root, generate, np, os, json, sha256
from consensus540 import reference
from audit525 import matrix
from delivered538 import OUT as TX, prepare, word, unpack


def load(seed):
    with np.load(OUT/f'{seed}.npz') as a:
        z = SimpleNamespace(**dict(a))
    z.start, z.guard = int(z.start), int(z.guard)
    z.s, z.i = int(z.s), int(z.i)
    assert z.sha.item() == (root/str(z.s)/'ready').read_text()
    z.y *= z.rot
    z.clean *= z.rot
    return z


def exact(z, seed, words):
    p = root/str(z.s)
    t, order, original, digest, _ = json.loads((p/'receiver').read_text())
    n = (p/'audio').stat().st_size//8
    def pack(w):
        data = np.packbits(np.roll((w>>np.arange(40))&1,6)).tobytes()
        assert word(unpack(data.hex())) == w
        return data
    args = [TX/'probe', t[0], 'short', *t[1:9], z.i, order, 'unused', 'unused']
    env = dict(os.environ, PAYLOAD524=str(z.s), NOISE526=str(original))
    data = subprocess.check_output(list(map(str,args)), env=env, input=b''.join(map(pack,words)))
    a = np.frombuffer(data, 'f8')
    assert sha256(a[:n]).hexdigest() == digest
    sigma = np.sqrt(a[5*n])
    np.testing.assert_allclose(sigma, z.scale, rtol=0, atol=1e-10)
    tx = a[5*n+1:].reshape(len(words)+1,3*n)[:, :n]
    np.testing.assert_array_equal(tx[0], tx[1])
    white = generate([original,seed])[0][:, :n]*sigma
    np.testing.assert_allclose(white[0], a[n:2*n]-tx[0], rtol=0, atol=1e-11)
    delta = tx[1:]-tx[0]
    distance = np.linalg.norm(delta,axis=1)/(2*sigma)
    advantage = (np.sum(delta**2,axis=1)-2*delta@white[1])/(2*sigma**2)
    return distance, advantage


def swap(z, w, radius, omit=None):
    # Rows use gains trained on clean and observed samples respectively.
    # Columns test those same frozen gains on clean and observed samples.
    x = matrix(z, w)
    k = np.arange(len(x))+z.start
    obs = np.stack([z.clean[1],z.y[1]],axis=1)
    terms = np.zeros((40,2,2))
    for j in range(40):
        lo, hi = 64*j, 64*(j+1)
        test = (k>=lo)&(k<hi)
        train = ((k<lo-z.guard)|(k>=hi+z.guard))&(k>=lo-64*radius)&(k<hi+64*radius)
        if omit is not None:
            train &= (k<64*omit-z.guard)|(k>=64*(omit+1)+z.guard)
        g, _, rank, _ = np.linalg.lstsq(x[train],obs[train],rcond=None)
        assert rank==2
        pred = x[test]@g
        terms[j] = (abs(obs[test,None,:]-pred[:,:,None])**2).sum(0)
    return terms*1000/np.vdot(z.y[1],z.y[1]).real


def parts(v):
    a,b,c,d = v.ravel()
    return np.array([a,b-a,c-a,d-c-b+a])


def audit(seed):
    z = load(seed)
    truth = reference(z.s,z.i)
    selections = [closest(v) for v in z.values]
    words = [truth]+[z.words[j] for a,b,_,_ in selections for j in (a,b)]
    distances, benefits = exact(z, seed, words)
    print(seed, 'listed', truth in z.words, 'distances SD and truth nats for leader/rival',
          np.round(distances[1:],3), np.round(benefits[1:],3))
    for idx,(j,l,k,stable) in enumerate(selections):
        r = 3+2*idx
        leader, rival = z.words[[j,l]]
        gap = swap(z,rival,r)-swap(z,leader,r)
        np.testing.assert_allclose(gap[:,1,1],z.values[idx,l]-z.values[idx,j],atol=1e-8,rtol=0)
        keep = np.arange(40)!=k
        terms = parts(gap[keep].sum(0))
        np.testing.assert_allclose(terms.sum(),stable,atol=1e-8,rtol=0)
        refit = swap(z,rival,r,k)-swap(z,leader,r,k)
        print(r, 'errors', int(leader^truth).bit_count(), int(rival^truth).bit_count(),
              'drop', k, 'full margin', round(float(gap[:,1,1].sum()),4),
              'clean,test,train,interaction',np.round(terms,4),
              'deleted/refit',np.round([stable,refit[keep,1,1].sum()],4),flush=True)


if __name__ == '__main__':
    prepare()
    for _,_,seeds in CASES:
        for seed in seeds:
            audit(seed)
