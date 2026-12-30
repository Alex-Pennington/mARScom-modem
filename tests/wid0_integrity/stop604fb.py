# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace four synthetic #103 inputs, retaining fragment boundaries."""
from trace604fa import Path, TemporaryDirectory, build, run, parse
from kit604ew import build as plain


def damage(ref, i, words):
    # D lines are in transmitted order, including fill after the marker.
    data=ref+'4b65a5b2'
    start=10*i
    def section(lo,hi):
        left=max(start,lo)
        right=min(start+10,hi)
        if left>=right:
            return (0,)*len(words)
        return tuple((int(w[left-start:right-start],16)^int(data[left:right],16)).bit_count()
                     for w in words)
    return section(0,len(ref)),section(len(ref),len(data))


# seed, dB, correct payload length in bits, EOM position, blocks
CASES = [(34126403,8,224,-1,4),(34126403,-3,224,-1,0),
         (34126412,-3,192,-1,5),(34126412,8,192,192,6)]


def count(ref, output):
    n = min(len(ref),len(output))
    errors = (int('0'+ref[:n],16)^int('0'+output[:n],16)).bit_count()
    return errors,output[n:]


def report():
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        build(d/'trace',guard=True)
        plain(d/'plain')
        for seed,snr,bits,pos,n in CASES:
            sign=1 if seed==34126403 else -1
            t=[seed,snr,75*sign,20*sign,.5,6,300,2700,'dual']
            control,_=run(d,d/'plain',t,2)
            traced,raw=run(d,d/'trace',t,2)
            assert control==traced
            ref,arms,_=traced
            assert len(ref)*4==bits
            data=parse(raw) if raw else [([],[]),([],[])]
            for k,arm in enumerate(arms):
                q,blocks=data[k]
                result=count(ref,arm[-1])
                print(seed,snr,k,arm[:5],4*len(arm[-1]),result,flush=True)
                assert arm[2:5]==[int(pos>=0),pos,n]
                assert 4*len(arm[-1])==(bits if pos>=0 else n*40)
                assert result[0]==(23 if seed==34126403 and snr==8 and not k else 0)
                assert result[1]==('4b' if n==5 else '')
                assert len(blocks)=={0:0,4:5,5:6,6:6}[n]
                if n in (4,5):
                    _,quality,_,pending,last=blocks[-1]
                    assert quality<.25 and not pending and last[0]!=last[2]
                if not blocks:
                    continue
                assert ''.join(b[4][2] for b in blocks[:n])[:len(arm[-1])]==arm[-1]
                for i,(_,quality,alt,pending,decisions) in enumerate(blocks):
                    stages=decisions or ()
                    if i<n and stages:
                        payload,marker=damage(ref,i,stages)
                        assert marker[2]==0 and payload[2]==(23 if n==4 and i==3 and not k else 0)
                    print(i,round(quality,6),alt,pending,
                          damage(ref,i,stages) if stages else 'no decisions',
                          'disagree' if stages and stages[0]!=stages[2] else '',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
