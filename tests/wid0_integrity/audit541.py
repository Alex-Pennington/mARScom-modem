# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc cross-check. Evaluate the prior frozen delivery decision on
the existing stop-check grids. Never pool with either frozen result.
"""
from guarded541 import trial,stock
from attribution541 import audit
from unittest.mock import patch
import attribution541
from holdout541 import OUT


if __name__=='__main__':
    for s in range(5411501,5411507):
        trial(s)
        if s in (5411501,5411502,5411503):
            with patch.object(attribution541,'OUT',OUT):
                audit(s)
