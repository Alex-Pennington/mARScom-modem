# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the actual stop rule with isolated archive paths. No parser edits."""
from pathlib import Path
from unittest.mock import patch
import json
import mix535
import passband533
import replay533
from previous544 import audit


def gate(s,noise):
    folder = Path('acquisition544')/str(noise)
    with (patch.object(mix535,'ROOT',folder),patch.object(replay533,'ROOT',folder),
          patch.object(passband533,'ROOT',folder)):
        _,_,_,_,[out] = json.loads((folder/str(s)/'receiver').read_text())
        return mix535.entry(s,out)


if __name__=='__main__':
    for s,i,seed in [(5420505,1,5441001),(5420502,5,5441005)]:
        assert gate(s,seed)=='stock'
        reason = gate(s,seed+1)
        print(s,seed+1,'entry',reason,flush=True)
        assert reason=='preamble'
        audit(s,i,seed)
