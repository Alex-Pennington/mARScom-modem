# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify branch isolation and inject endpoint faults without a new panel."""
from unittest.mock import patch
from pathlib import Path
import blind528 as b
from capture525 import setup

previous = """4806902 5fd58910a490ec98
4701004 d3f7d0c55cdfab1e
4700083 98d4f80159218bbd
4700096 b1cf67e684f44254
4700182 61ff57ba00e0428b
4700202 93887a4f4b5cdfac
4700784 1a914840dcdb6290
4700985 800a5e356026ca87
4701030 6750889450742cbb
4710175 df25ead4393227d3
4710365 4067a2687e2ceade
4710420 fc5e150fc194ddfd
4710436 b8f8dc185e1dcd47
4710427 745b4b23abb4a15f"""


def dispatch():
    for line in previous.splitlines():
        seed, prefix = line.split()
        seed = int(seed)
        t, order = setup(seed)
        records = []
        run = b.run

        def record(*a, **k):
            digest, summary, logs = run(*a, **k)
            assert digest.startswith(prefix)
            records.append(summary[-1][0])
            return digest, summary, logs

        with patch.object(b,'run',record):
            arms, outputs = b.check(t, order, seed, seed)
        assert len(records) == 1 and records[0][5] > 0
        assert outputs == {(): records[0]} and not any(arms.values())


def faults():
    # One eight-bit payload, 32 trailing marker bits, total 40.
    stock = [1,1,1,8,1,0,0,0,'00']
    t = [1,-3,75,20,1,0,450,2550,'single','0']
    z = b.SimpleNamespace(full=[33]+[0]*7, truth=-1, initial=0,
                          bank=None, start=None, guard=None, y=None, soft=None, ranked=None)
    for fault in (None,0,1,2,3,4,8):
        def fake(cmd, order, path, *a, **k):
            if not a:
                path.touch(exist_ok=False)
                return 'same',(cmd,'80',[stock]),[]
            if cmd[-1] == '023':
                path.with_suffix('.0.3').touch(exist_ok=False)
                return 'same',(cmd,'80',[[*stock[:5],1,0,0,'00']]*3),['margin 33 1']*3
            out = [*stock[:5],1,0,0,'80']
            if fault is not None:
                out[fault] = '81' if fault == 8 else out[fault]+1
            return 'same',(cmd,'80',[out]),['changed 33']

        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp, patch.multiple(b, run=fake, work=Path(tmp), read=lambda *_: z):
            _, outputs = b.check(t,1,1,1,selector=lambda *_: 1<<34)
            if fault is None:
                assert outputs[(0,)][-1] == '80'
            else:
                assert outputs[(0,)] is stock


if __name__ == '__main__':
    faults()
    dispatch()
