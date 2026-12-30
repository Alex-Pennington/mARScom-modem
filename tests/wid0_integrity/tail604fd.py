# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe two further decisions after a weak disagreement. Never append them."""
from stop604fb import CASES, damage, count, plain
from trace604fa import Path, TemporaryDirectory, build, parse, run


def shadow(f, replace):
    key='    long accepted_end = pos;'
    replace(f,key,key+'\n    int shadow604=0;')
    key='        if (weak_block && v != refined) break;'
    replace(f,key,'''
        // Shadow decisions never reach pending, outbits or the EOM scanner.
        if (shadow604) {
            if (++shadow604==3) break;
            continue;
        }
        if (weak_block && v != refined) {
            shadow604=1;
            continue;
        }''')


def fill(bits,i,words):
    n=max(0,min(40,40*(i+1)-bits-32))
    return [(int(w,16)&((1<<n)-1)).bit_count() for w in words]


def report():
    with TemporaryDirectory() as temp:
        d=Path(temp)
        build(d/'tail',guard=True,modify=shadow)
        plain(d/'plain')
        for seed,snr,bits,pos,n in CASES:
            if not n:
                continue
            sign=1 if seed==34126403 else -1
            t=[seed,snr,75*sign,20*sign,.5,6,300,2700,'dual']
            control,_=run(d,d/'plain',t,2)
            result,raw=run(d,d/'tail',t,2)
            assert result==control
            ref,arms,_=result
            assert len(ref)*4==bits
            for k,(_,blocks) in enumerate(parse(raw)):
                arm=arms[k]
                assert arm[:5]==[1,1,int(pos>=0),pos,n]
                assert count(ref,arm[-1])==((23 if n==4 and not k else 0),
                                            '4b' if n==5 else '')
                assert len(blocks)==(bits+32+39)//40
                assert ''.join(b[4][2] for b in blocks[:n])[:len(arm[-1])]==arm[-1]
                for i in range(n-1,len(blocks)):
                    _,q,alt,pending,words=blocks[i]
                    assert words and not pending
                    print(seed,snr,k,i,round(q,6),damage(ref,i,words),
                          fill(bits,i,words),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
