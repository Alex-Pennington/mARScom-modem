"""Probe unmarked block sizing. Synthetic reports are not modem outcomes."""
from hashlib import sha256
from pathlib import Path
import sys

from unmarked850 import require


def verdict(cc, mode, size, count, bad):
    data = bytes(size)
    rec = dict(mode=mode, start_s=None)
    win = {i: 'real' for i in range(1, count+1)}
    if bad:
        win[count] = 'NOT REAL'
    msg = dict(mode=mode, bytes=size, sha=sha256(data).hexdigest()[:12],
               blocks=[(1., 1.)]*count, window=win, garbled=False, success=True)
    cache = {(0., 1., 0.): (0, None, [msg])}
    return cc.content_check({'require-pass-reports': True}, None, rec, data,
                            0., 1., cache=cache)


def run(root):
    sys.path.insert(0, str(root/'tools'))
    import content_check as cc
    src = (root/'reencode_check.py').read_text()
    require('blocks = len(payload) // int(BPS[rate] * pre_s / 8)' in src, 'sizing changed')
    for mode in ('150S', '300S', '600S', '1200S', '2400S', '150L', '300L'):
        rate = int(mode[:-1])
        short = mode.endswith('S')
        bits = rate * (6 if short else 48) // 10
        stride = int(rate * (0.6 if short else 4.8) / 8)
        require(cc.block_bytes(mode) == stride, 'stride')
        for k in (12, 44):
            n, rem = divmod(k*bits, 8)
            require(not rem, 'aligned extent')
            sizes = [n-1, n, n+1]
            nominal = [s*8//bits for s in sizes]
            playback = [s//stride for s in sizes]
            ok = verdict(cc, mode, n, k, False)
            wrong = verdict(cc, mode, n, k, True)
            require(wrong['verdict'] == 'content wrong' and wrong['verified_bytes'] == 0, 'wrong')
            require(ok['verified_bytes'] <= n and cc.is_real(ok) == (bits%8 == 0), 'coverage')
            require(nominal == [k-1, k, k], 'boundary')
            if not bits%8:
                require(playback == nominal and ok['payload_blocks'] == k, 'control')
            print(mode, k, n, playback, ok['payload_blocks'], ok['verified_bytes'], cc.is_real(ok))


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
