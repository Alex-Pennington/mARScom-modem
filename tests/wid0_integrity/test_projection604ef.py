# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from projection604ef import matrices, project_score, np
from fingers604ee import products


class TestProjection(TestCase):
    def test_complex_projection(self):
        a = np.arange(240).reshape(3, 40, 2)
        z = np.cos(a) + 1j*np.sin(a*.35)
        h = matrices(z)
        np.testing.assert_array_equal(h, h.conj().transpose(0, 2, 1))
        for r in [0, 1j, -.25-.25j, 1-2j]:
            direct = (z @ np.array([1., r])) / np.hypot(1, abs(r))
            np.testing.assert_allclose(project_score(h, r),
                                       products(direct[..., None]).sum((1, 2)),
                                       atol=1e-11)

    def test_phase_null(self):
        z = np.tile([1., 1j], (1, 40, 1))
        h = matrices(z)
        self.assertAlmostEqual(project_score(h, 1j)[0], 0)
        self.assertAlmostEqual(project_score(h, -1j)[0], 80)
