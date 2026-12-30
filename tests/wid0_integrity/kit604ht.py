# SPDX-License-Identifier: GPL-3.0-or-later
"""Test recovered versus measured-zero delay blocks without changing production."""
from pathlib import Path
from unittest.mock import patch
import sys
import kit604hs


def build(dest):
    old=kit604hs.instrument
    def change(header,replace):
        old(header,replace)
        key='pending.empty() && !(bq < 0.32 && alt_wins) && v != refined'
        replace(header,key,
                'pending.empty() && (!(bq < 0.32 && alt_wins) || '
                '(recovery_delay_measured && recovery_delay == 0)) && v != refined')
        # Always log both phase maxima even when the gain decision splits.
        replace(header,'for (int col = 0; valid && col < 4; ++col)',
                'for (int col = 0; !shared604.empty() && col < 4; ++col)')
    with patch.object(kit604hs,'instrument',change):
        kit604hs.build(dest)


if __name__=='__main__':
    build(Path(sys.argv[1]))
