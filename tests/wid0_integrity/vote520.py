# SPDX-License-Identifier: GPL-3.0-or-later
"""Payload risk from neighboring closed paths. No reference in scoring.
One vote per distinct payload after excluding stock and the proposal."""
from functools import lru_cache
import numpy as np
from rank519 import gain, partial, cases, inputs, read, capture, shift, offsets, rank
from own519 import terms, reductions
from ridge518 import decide
from gate516 import unpack, fixture
from list514 import digits

panel = [cases[3], cases[2], partial, gain, *cases[:2], *cases[4:]]


def binary(d):
    return np.stack([d >> 1, d & 1], axis=2).reshape(-1,80).astype(np.uint8)


@lru_cache(maxsize=1)
def decoder():
    # Construct a left inverse of the 80-by-40 tail-biting encoder.
    matrix = binary(digits(np.eye(40,dtype=int))).T.copy()
    op = np.eye(80,dtype=np.uint8)
    for k in range(40):
        j = k + np.flatnonzero(matrix[k:,k])[0]
        for x in (matrix, op):
            x[[k,j]] = x[[j,k]]
        rows = np.flatnonzero(matrix[:,k])
        rows = rows[rows!=k]
        matrix[rows] ^= matrix[k]
        op[rows] ^= op[k]
    assert np.array_equal(matrix,np.eye(80,40,dtype=np.uint8))
    return op[:40].T


def payloads(d):
    encoded = binary(d)
    bits = (encoded @ decoder()) & 1
    assert np.array_equal(digits(bits.astype(int)),d)
    return np.roll(bits,6,axis=1)


def rankings(v,adj):
    bank = shift(v)
    return np.stack([rank(v,bank(k),lambda x:x)[0] for k in offsets(v,adj,bank)[1:]])


def voters(bits,stock,proposal,scores):
    # Deduplicate in score order and backfill to the requested depth.
    order = np.argsort(-scores,kind='stable')
    _,first = np.unique(np.packbits(bits[order],axis=1),axis=0,return_index=True)
    order = order[np.sort(first)]
    valid = (bits[order]!=stock).any(1) & (bits[order]!=proposal).any(1)
    return order[valid]


def vote(bits,s,p,scores,depth):
    order = voters(bits,s,p,scores)[:depth]
    assert len(order)==depth
    changed = s!=p
    support = (bits[order][:,changed]==p[changed]).sum(0)
    diff = 2*support-depth
    per_path = (bits[order]!=s).sum(1)-(bits[order]!=p).sum(1)
    assert diff.sum()==per_path.sum()
    return float(diff.sum()/depth), int((diff>0).sum()), int((diff==0).sum()), order


def audit(t,i):
    z,adj = capture(t,i)
    v = inputs(z)
    native = read(t,i)
    j,label,gaps = decide(v,adj,native)
    bits = payloads(v.d[:-1])
    n = len(bits)
    duplicates = n-len(np.unique(np.packbits(bits,axis=1),axis=0))
    assert np.array_equal(bits[z.ini],np.roll(native[0][1],6))
    truth = np.unpackbits(np.frombuffer(bytes.fromhex(fixture(t[0])),dtype=np.uint8))[40*i:40*i+40]
    assert np.array_equal((bits!=truth).sum(1),z.errors[:-1])
    key = (t[0],t[2],i,n,duplicates)
    if j is None:
        print(*key,label,int(z.errors[z.ini]),flush=True)
        return
    assert np.packbits(bits[j]).tobytes().hex()==unpack(v.d[j])
    rows = terms(native[2],native[3],v.d[z.ini],v.d[j])
    full,omit = reductions(rows[-1])
    accepted = bool(full>0 and omit.min()>0 and min(gaps)>0)
    scores = rankings(v,adj)
    assert np.all(scores.argmax(1)==j)
    s,p = bits[z.ini],bits[j]
    votes = [[vote(bits,s,p,row,k) for k in (8,16,32)] for row in scores]
    overlap = len(set(votes[0][1][-1]) & set(votes[1][1][-1]))
    print(*key, int(z.errors[z.ini]),int(z.errors[j]),accepted,
          int((p!=s).sum()),[[r[0] for r in row] for row in votes],
          [r[1][1:3] for r in votes],overlap,flush=True)


if __name__=='__main__':
    for key,block in panel:
        audit(key,block)
