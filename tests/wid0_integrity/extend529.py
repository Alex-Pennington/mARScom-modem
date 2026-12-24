# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply the frozen suffix check to later weak-block stops on the same fade.
Confirm the stock decision and grids against the earlier private capture."""
from unittest.mock import patch
import trace529
import map529
import suffix529
from trace529 import root, Path, json

extra = Path('extend529')


def check(seed):
    path = root/str(seed)
    t,order,noise,digest,[stock] = json.loads((path/'receiver').read_text())
    extra.mkdir(mode=0o700,exist_ok=True)
    if not (extra/'probe').exists():
        (extra/'probe').symlink_to((root/'probe').resolve())
    with patch.object(trace529,'root',extra), patch.object(map529,'root',extra), \
            patch.object(suffix529,'root',extra):
        if not (extra/str(seed)/'receiver').exists():
            trace529.capture(t,order,seed,noise)
        sha,rows,_ = map529.read(seed)
        assert digest==sha and stock==rows[0]
        for item in path.glob('stock.*'):
            assert item.read_bytes()==(extra/str(seed)/item.name).read_bytes()
        suffix529.test(seed)


if __name__=='__main__':
    for seed in (5291102,5291104):
        check(seed)
