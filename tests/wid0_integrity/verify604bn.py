# SPDX-License-Identifier: GPL-3.0-or-later
"""Independently check split feasibility with pair indicators and direct scores."""
from itertools import combinations
from scipy.optimize import milp, Bounds, LinearConstraint
from neighbors604bl import np, sys, Path, cached, digits, gains


def model(c, w, t):
    edges = [(i, j) for i, j in combinations(range(40), 2) if j-i <= 8]
    n = 40+len(edges)
    rows, limits = [], []
    for k, (i, j) in enumerate(edges, 40):
        # y = 1 exactly when bits i and j select the same group.
        for coeff, cap in [((1, -1, 1), 1), ((-1, 1, 1), 1),
                           ((1, 1, -1), 1), ((-1, -1, -1), -1)]:
            row = np.zeros(n)
            row[[i, j, k]] = coeff
            rows.append(row)
            limits.append(cap)
    z = c[np.arange(40), :, t]
    for i, old in enumerate(t):
        for d in range(4):
            if d == old:
                continue
            row = np.zeros(n)
            diff = c[i, :, d]-z[i]
            for k, (a, b) in enumerate(edges, 40):
                if i in (a, b):
                    other = z[a+b-i]
                    term = diff.real*other.real+diff.imag*other.imag
                    row[k] = term@w[15:]*(9-b+a)/36
            rows.append(row)
            energy = (abs(c[i, :, d])**2-abs(z[i])**2)@w[:15]
            limits.append(1e-6-energy)
    balance = np.zeros(n)
    balance[:40] = 1
    lb, ub = np.zeros(n), np.ones(n)
    ub[0] = 0  # Complement symmetry.
    res = milp(np.zeros(n), integrality=balance, bounds=Bounds(lb, ub),
               constraints=[LinearConstraint(rows, -np.inf, limits),
                            LinearConstraint(balance, 20, 20)],
               options={'time_limit': 10})
    if res.status == 2:
        return 'excluded'
    if not res.success:
        raise RuntimeError(res.message)
    m = res.x[:40] > 0.5
    assert m.sum() == 20
    for subset in (m, ~m):
        assert gains(c, w, t, subset).max() < 2e-6
    return 'feasible'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, c, w, a, b, t in cached(Path(sys.argv[1])):
        print(s, j, level, model(c, w, digits(t[None])[0]), flush=True)
