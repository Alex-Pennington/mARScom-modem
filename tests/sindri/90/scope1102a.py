# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent symbol and application logic diagnostic, no recording or RX."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'tools'),str(ROOT/'third_party/m110-modem/test/rx')]
import content_check as cc
import reencode_check as rc

RATE = '600'
MODE = RATE+'L'
U,K = rc.FRAME[RATE]
N = 288
BB = cc.block_bytes(MODE)
TRUTH = bytes((37*i+11)%256 for i in range(4*BB))


def block(index,changes,weak):
    # Construct frame counts, not a physical channel. In a strong block
    # each changed symbol is a far miss, in a weak block none is far.
    miss = np.bincount(changes,minlength=N)
    assert len(miss)==N and max(miss)<=U
    pok = np.full(N,15 if weak else K)
    dok = np.full(N,15 if weak else U)-miss
    dp = np.zeros((N,len(rc.TAUS)),int)
    dd = dp.copy()
    if not weak:
        dd[:] = miss[:,None]
    sep = np.full(N,1.0 if weak else 100.0)
    out = StringIO()
    with redirect_stdout(out):
        rc.print_window_check(index,0,N,pok,dok,dp,dd,U,K,sep,RATE)
    match = cc.WINDOW_VERDICT_RE.fullmatch(out.getvalue().splitlines()[-1])
    assert match and int(match[1])==index+1 and cc.WINDOW_VERDICT_OK.match(match[2])
    return match[2],(pok.mean()/K,dok.mean()/U)


def assess(bit,positions,weak,recording):
    claim = bytearray(TRUTH)
    if bit:
        claim[bit//8] ^= 1<<(bit%8)
    assert len(set(positions))==len(positions)==(rc.CODE_WEIGHT if bit else 0)
    frames = [[] for _ in range(5)]
    for pos in positions:
        f,s = divmod(pos,U+K)
        assert s<U
        b,j = divmod(f,N)
        assert b in (bit//(8*BB),bit//(8*BB)+1) and j<N-rc.TAIL
        frames[b].append(j)
    verdicts,rows = zip(*(block(i,fs,i==weak) for i,fs in enumerate(frames)))
    # The checker and app see the same supplied claim. The reference
    # remains outside the application. Include a complete EOM tail.
    m = dict(start_s=0.,mode=MODE,bytes=len(claim),sha=sha256(claim).hexdigest()[:12],
             garbled=False,blocks=list(rows[:4]),tail='checked',tail_blocks=[(5,*rows[4])],
             window=dict(enumerate(verdicts,1)))
    rec = dict(mode=MODE,start_s=0. if recording else None)
    c = cc.content_check({},None,rec,bytes(claim),0.,30.,cache={(0.,30.,0.):(0,None,[m])})
    n = c['verified_bytes']
    result = cc.burst_result(True,c)[0]
    assert cc.is_real(c)==(result==cc.REAL)
    return [len(x) for x in frames],c['verdict'],n,result,claim[:n]!=TRUTH[:n]


def report(exe,boundary):
    end = boundary*8*BB
    lines = subprocess.check_output([exe,str(boundary)],text=True).splitlines()
    assert [int(l.split()[0]) for l in lines]==[0,end-1440,*range(end-7,end)]
    for line in lines:
        bit,*pos = map(int,line.split())
        for weak in (None,boundary):
            row = assess(bit,pos,weak,True)
            assert row==assess(bit,pos,weak,False)
            changes,verdict,n,status,error = row
            if not bit:
                assert not error and n==(len(TRUTH) if weak is None else boundary*BB)
                assert status==(cc.REAL if weak is None else cc.UNVERIFIED)
            elif bit==end-1 and weak is not None:
                assert error and n==bit//8+1==boundary*BB and status==cc.UNVERIFIED
            else:
                assert not error and n==0 and status==cc.CONTENT_WRONG
            print(bit,'weak block',None if weak is None else weak+1,*row)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for boundary in (2,1,3,4):
        report(sys.argv[1],boundary)
