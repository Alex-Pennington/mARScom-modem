# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute a forced score deficit to signal, interference with noise and noise alone.
No raw waves or reference words for the receiver. Keep diagnostics private."""
from pathlib import Path
from unittest.mock import patch
import clean526
from blind528 import audit525, work, read, passes, projected_list, profile, np, unpack, os, run, baseline
from payload_audit import fixture
from trend526 import basis, matrix

dest = Path('split528')


def build():
    change = clean526.change

    def independent_noise(s, old, new):
        if old == '    if(mode=="null"){':
            new = change(new, 'j==0?seed:', 'j==0?std::stoi(std::getenv("NOISE526")):')
        return change(s, old, new)

    with patch.multiple(clean526, root=work, work=dest, change=independent_noise):
        clean526.build()


def capture(channel, seed, noise, i, first, expected):
    path = dest/str(seed)
    name = f'{seed}.{i}.3'
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), OUT525=str(path),
                      INDEX526=str(i), START526=str(first), DRAWS526='4', SHIFT524='0')
    t = [channel,-3,75,20,1,0,450,2550,'single']
    digest, (_, label, _), _ = run([*t,'0'],1,path,exe=baseline/'probe')
    assert digest.startswith(expected)
    other, (_, check, _), _ = run([*t,'3'],1,path,True,dest/'probe')
    assert digest == other and label == check
    path.unlink()
    assert label[i*10:i*10+10] == fixture(seed)[i*10:i*10+10]
    assert (dest/name).read_bytes() == (work/name).read_bytes()
    (dest/(name+'.checked')).write_text(digest)


def measure(seed, i):
    audit525.root = work
    z = read(seed,i)
    ref = unpack(fixture(seed)).astype(int)[i*40:i*40+40]
    truth = int(np.roll(ref,-6) @ (1 << np.arange(40)))
    waves = np.fromfile(dest/f'{seed}.{i}.waves',complex).reshape(6,*z.y.shape)
    error = abs(z.y-waves[0]-waves[1]).max()
    assert error < 1e-10
    y = np.vstack([waves[0,1],waves[1,1],z.y[1],waves[0,1]+waves[2:,1]])
    words = np.unique(np.r_[*passes(z),projected_list(z)[0],truth])
    pos = int(np.searchsorted(words,truth))
    scores = profile(z,words,y)
    rival = int(np.argsort(-scores[2])[int(pos == scores[2].argmax())])
    diff = scores[:,pos]-scores[:,rival]
    # Check clean and noisy projections independently with QR.
    design = basis((np.arange(len(y[0]))+z.start+.5)/1280-1)
    cross = []
    for k in (pos,rival):
        Q, _ = np.linalg.qr(matrix(z,words[k])[:,0,None]*design)
        a = y@Q.conj()
        np.testing.assert_allclose((abs(a)**2).sum(1), scores[:,k], rtol=1e-10)
        cross.append(2*np.vdot(a[0],a[1]).real)
    mixed = cross[0]-cross[1]
    np.testing.assert_allclose(diff[0]+diff[1]+mixed,diff[2],atol=1e-9,rtol=0)
    rank = 1+(scores > scores[:,pos,None]+1e-9).sum(1)
    print(seed, 'reconstruct', error, 'clean, noise, cross, total', np.round(
        [diff[0],diff[1],mixed,diff[2]],5), 'ranks clean, noisy, 4 new', rank[[0,2,3,4,5,6]],
        'errors of best noisy rival', (int(words[rival])^truth).bit_count(),flush=True)


if __name__ == '__main__':
    if not (dest/'probe').exists():
        build()
    for case in [(5281052,5281203,5281303,6,5281401,'0c78d47e8080f43b'),
                 (5270801,5280102,5271003,7,5281405,'34d8a22c4c6c47d7')]:
        if not (dest/f'{case[1]}.{case[3]}.3.checked').exists():
            capture(*case)
        measure(case[1],case[3])
