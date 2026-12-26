# SPDX-License-Identifier: GPL-3.0-or-later
"""Can older history be screened by its next observed agreement word?

Post-558 retrospective mechanism test; no previously disputed word or
558 held-out word is used. Prior scale/power from oldest only. Freeze the
compatibility rule before running: next-word mean z^2 in [0.5,2], all
absolute z <=3, and mean Gaussian nll better than zero-mean prior. Compare
this screen to the separate already-recorded 558 transfer; it is not fresh
independent validation and cannot justify receiver admission.
"""
from time import process_time
import numpy as np
from scipy.linalg import solve
from calibration558 import (CASES, basis_order, record, verify_noise,
        quadratic_scale, train, directions, evaluate, vector, noise_variance)


def run():
    order=basis_order()
    for seed,words in CASES:
        start=process_time()
        older=record(seed,words[0],-2,None,order)
        recent=record(seed,words[1],0,older.freq,order)
        assert np.floor(recent.coords[recent.keep][0])-np.floor(older.coords[older.keep][-1])>546
        for r in (older,recent):
            verify_noise(r)
        scale,power=quadratic_scale(older)
        hist=train([older],scale,power)
        zero=([],scale/power*np.eye(older.X.shape[1]),np.zeros(older.X.shape[1]))
        pro=list(directions(recent,hist[-1]))
        print(seed,'zero-mean prior',flush=True)
        control=evaluate([],recent,zero,pro,scale,power)
        print(seed,'old-only forecast',flush=True)
        scores=evaluate([older],recent,hist,pro,scale,power)
        # Independent reconstruction of directional z for max-deviation check.
        normals,H,beta=hist
        A=vector(recent.X);err=vector(recent.y)-A@beta
        z=[]
        T=normals[0][0]
        for _,v in pro:
            E=A.T@v
            coeff=T.T@solve(H,E,assume_a='pos')
            B=E-vector(older.X).T@coeff
            var=scale*(noise_variance(recent.noise,v)+noise_variance(older.noise,coeff))+.5*power*(B@B)
            z.append(float(v@err/np.sqrt(var)))
        np.testing.assert_allclose(np.mean(np.square(z)),scores[1],atol=1e-10)
        compatible=bool(.5<=scores[1]<=2 and max(abs(np.array(z)))<=3 and scores[2]<control[2])
        print(seed,'compatible older history?',compatible,'max |z|',round(max(abs(np.array(z))),5),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
