# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze the one-sample veto plus exact agreement of the two methods
at each timing. Only full block 6 or 8 of stock EOM 360 at a nonweak
first/refined split with zero detected delay. Require a fresh gain
and no loss, increased errors, new wrong delivery or null acceptance.
Compare four new profiles for each of two fades, one null per profile."""
from trace515 import root, subprocess, execute, capture, load, fixture, folder, np
from compare515 import inputs, offsets, shift, expanded, existing, digits, thread_time
from short513 import src

def jobs():
    payloads=[s for s in range(5152001,5153001) if len(fixture(s))==90][:8]
    assert len(payloads)==8
    for group,(ref,block,snr) in enumerate([(4790011,6,-1),(5141021,8,3)]):
        start=5151001+group*128
        program=src.replace('4791001',str(ref)).replace('6*5120',f'{block}*5120')
        program=program.replace('5100001',str(start)).replace('5100128',str(start+127))
        name=root/f'rank{group}'
        name.with_suffix('.cpp').write_text(program)
        subprocess.run(['g++','-O2','-std=c++17','-Itrace515',str(name.with_suffix('.cpp')),
                        '-o',str(name)],check=True)
        fades=[int(l.split()[0]) for l in subprocess.check_output([name],text=True).splitlines()]
        assert len(set(fades))==4
        for j,fade in enumerate(fades):
            i=4*group+j
            yield payloads[i],fade,5153001+i,snr,block,block

def select(z,adjacent):
    bank=shift(z)
    ks=offsets(z,adjacent,bank)
    if np.ptp(ks)>1:return 'timing',None
    candidate=None
    for k in ks:
        A=bank(k)
        bits,s=expanded(z,A,k,adjacent,bank)
        if (s==s.max()).sum()!=1:return 'tie',None
        if candidate is not None and not np.array_equal(bits,candidate):return 'timing split',None
        candidate=bits
        winner,_=existing(z,A)
        if not np.array_equal(digits(bits[None])[0],z.d[winner]):return 'method split',None
    return 'agree',np.packbits(np.roll(candidate,6)).tobytes().hex()

def check(t,mode):
    stock=execute(t,mode)
    (hdr,data,rows),cpu,rss=stock
    seed,fade,n,snr,i,_=t
    if hdr[2]!='1':
        print(t,mode,'missing',cpu,rss,flush=True)
        return
    if mode=='null':
        print(t,mode,'reject null acceptance',flush=True)
        return
    if hdr[:4]!=['1','1','1','360'] or len(data)!=90:
        print(t,mode,'wrong length or ID, retained',flush=True)
        return
    row,=[r for r in rows if int(r[0])==i]
    status='skip'
    elapsed=0.
    out=data
    if float(row[1])>=.25 and int(row[3]):
        capture(t,stock)
        if list((folder(t)/'grid510/private').iterdir()):
            z,adjacent=load(t,i)
            a=10*i
            raw=np.unpackbits(np.frombuffer(bytes.fromhex(data[a:a+10]),dtype=np.uint8)).astype(int)
            assert np.array_equal(digits(np.roll(raw,-6)[None])[0],z.d[z.ini])
            start=thread_time()
            status,repl=select(inputs(z),adjacent)
            elapsed=thread_time()-start
            if repl is not None:out=data[:a]+repl+data[a+10:]
        else:status='no zero-delay probe'
    def errors(x):return (int(x,16)^int(fixture(seed),16)).bit_count()
    print(t,mode,status,errors(data),errors(out),cpu,rss,round(elapsed,4),flush=True)

if __name__=='__main__':
    for t in jobs():
        for mode in ('single','null'):check(t,mode)
