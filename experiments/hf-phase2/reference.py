"""Developer check. NumPy only on the reference host. No worker dependency."""
import hashlib
import itertools
import json
import multiprocessing
import os

os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
import trial


def reference(case):
    task, seed, d, fd10, db = case
    x,a,b,y,n0 = trial.data(seed,d,fd10,db,trial.N)
    x,a,b,y = map(np.asarray, (x,a,b,y))
    k = np.arange(3*d,3*d+trial.N)
    truth = x[k]
    idx = k[::trial.STEP]
    # Construct the full convolution matrix and use dense least squares.
    H = np.zeros((len(idx),6,5),complex)
    for j in range(5):
        H[:,j,j], H[:,j+1,j] = b[idx], a[idx]
    e = np.eye(6)[3]
    samples = y[k[:,None]+d*np.arange(-2,3)]
    def linear(lam):
        A = np.concatenate([H, np.broadcast_to(np.eye(5)*np.sqrt(lam),(len(H),5,5))],axis=1)
        w = np.linalg.pinv(A) @ np.r_[e,np.zeros(5)]
        scores = (samples * w.repeat(trial.STEP,axis=0)[:len(k)]).sum(axis=1).real
        return int(np.sum(scores*truth < 0))
    c = a[idx].conj().repeat(trial.STEP)[:len(k)]
    g = b[idx].repeat(trial.STEP)[:len(k)]
    raw = (c*y[k]).real
    cross = (c*g).real
    oracle = (raw-cross*x[k-d])*truth < 0
    # Separate feedback chains for each residue modulo delay.
    dec = np.empty(len(k),dtype=int)
    r,t = raw.tolist(),cross.tolist()
    for j in range(d):
        prev = int(x[k[j]-d])
        for i in range(j,len(k),d):
            prev = 1 if r[i] >= t[i]*prev else -1
            dec[i] = prev
    bad = dec != truth
    longest = max((sum(1 for _ in v) for flag,v in itertools.groupby(bad) if flag),default=0)
    row = dict(seed=seed,delay=d,fd10=fd10,db=db,bits=len(k),raw=int(np.count_nonzero(raw*truth<0)),
               zf=linear(0),mmse=linear(n0),dfe=int(bad.sum()),genie=int(oracle.sum()),
               propagated=int((bad & ~oracle).sum()),rescued=int((~bad & oracle).sum()),longest=longest)
    return task, row


if __name__ == '__main__':
    with multiprocessing.Pool(4) as pool:
        results = dict(pool.map(reference,trial.cases(),chunksize=2))
    table = {k:[row['seed'],hashlib.sha256(trial.encode(row)).hexdigest()] for k,row in results.items()}
    print(json.dumps(table,sort_keys=True,indent=1))

