# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a two-neighbor guard before and after single-bin deletion.
Include all interior blocks 1..8 of a 360-bit stock delivery with
nonweak disagreement and zero measured path delay. Freeze before
validation. Reject any deterioration by block, loss, new wrong or null
acceptance. Require a gain on a disjoint signal. Post-EOM replay only."""
from trace515 import root, fixture, np, subprocess, execute, capture, load, folder
from compare515 import offsets, shift, inputs, expanded, existing, digits, thread_time
from influence515 import deletion
from short513 import src

def jobs():
    seeds=[s for s in range(5155001,5156001) if len(fixture(s))==90][:4]
    assert len(seeds)==4
    for g,(ref,snr) in enumerate([(5151006,-1),(5151157,3)]):
        start=5154001+128*g
        program=src.replace('4791001',str(ref)).replace('5100001',str(start)).replace('5100128',str(start+127))
        program=program.replace('i<4;i++','i<2;i++')
        if g:program=program.replace('i<40','i<80').replace('e/40','e/80')
        name=root/f'stable{g}'
        name.with_suffix('.cpp').write_text(program)
        subprocess.run(['g++','-O2','-std=c++17','-Itrace515',str(name.with_suffix('.cpp')),
                        '-o',str(name)],check=True)
        fades=[int(l.split()[0]) for l in subprocess.check_output([name],text=True).splitlines()]
        assert len(set(fades))==2
        for j,fade in enumerate(fades):
            i=g*2+j
            for mode in ('single','null'):yield (seeds[i],fade,5156001+i,snr),mode
    yield (5152182,5151006,5156005,-1),'single'
    yield (5152585,5151157,5156006,3),'single'

def choose(view,adjacent):
    bank=shift(view)
    ks=offsets(view,adjacent,bank)
    candidate=None
    for k in ks[1:]:
        A=bank(k)
        bits,v=expanded(view,A,k,adjacent,bank)
        if (v==v.max()).sum()!=1:return None,None
        if candidate is not None and not np.array_equal(candidate,bits):return None,None
        candidate=bits
        idx,_=existing(view,A)
        if not np.array_equal(digits(bits[None])[0],view.d[idx]):return None,None
    winner,_,gaps=deletion(view,adjacent)
    assert np.array_equal(digits(candidate[None])[0],view.d[winner])
    proposal=np.packbits(np.roll(candidate,6)).tobytes().hex()
    return proposal,float(gaps.min())

def test(t,mode):
    stock=execute((*t,1,8),mode)
    (hdr,data,rows),cpu,rss=stock
    if hdr[2]!='1':
        print(t,mode,'missing',cpu,rss,flush=True)
        return
    if mode=='null' or hdr[:4]!=['1','1','1','360'] or len(data)!=90:
        print(t,mode,'unaltered wrong',cpu,rss,flush=True)
        return
    eligible=[int(r[0]) for r in rows if 1<=int(r[0])<=8 and float(r[1])>=.25 and int(r[3])]
    votes={}
    elapsed=0.
    if eligible:
        key=(*t,min(eligible),max(eligible))
        capture(key,stock)
        for i in eligible:
            if not list((folder(key)/'grid510/private').glob(f'{i}-*')):continue
            z,adj=load(key,i)
            a=i*10
            raw=np.unpackbits(np.frombuffer(bytes.fromhex(data[a:a+10]),dtype=np.uint8)).astype(int)
            assert np.array_equal(digits(np.roll(raw,-6)[None])[0],z.d[z.ini])
            start=thread_time()
            votes[i]=choose(inputs(z),adj)
            elapsed+=thread_time()-start
    ref=fixture(t[0])
    def errors(x):return (int(x,16)^int(ref,16)).bit_count()
    out=[data,data]
    detail=[]
    for i,(word,gap) in votes.items():
        if word is None:
            detail.append((i,'split'))
            continue
        a=i*10
        changed=data[:a]+word+data[a+10:]
        delta=errors(changed)-errors(data)
        detail.append((i,delta,round(gap,7)))
        for arm in range(2):
            if arm==0 or gap>0:out[arm]=out[arm][:a]+word+out[arm][a+10:]
    print(t,mode,eligible,detail,list(map(errors,[data,*out])),cpu,rss,round(elapsed,4),flush=True)

if __name__=='__main__':
    for t,mode in jobs():test(t,mode)
