# SPDX-License-Identifier: GPL-3.0-or-later
"""Direct TX replay of distinct native words against the same exact fade.
Exposed mechanism checks only. Never output payloads or release decisions.
"""
from channel538 import (build, DEST, Path, change, compile_probe, np, subprocess,
                        json, os, root, sha256, unpack, word)
from phase537 import passes, grid

OUT = Path('delivered538')


def prepare():
    build()
    OUT.mkdir(mode=0o700,exist_ok=True)
    for sub in ('channel','m110d'):
        if not (OUT/sub).exists():
            (OUT/sub).symlink_to((DEST/sub).resolve(),target_is_directory=True)
    src = (DEST/'bench.cpp').read_text()
    src = src[:src.index('    for(int j=0;j<40;++j){')]+r"""
    if((idx+1)*5>int(payload.size()))std::abort();
    while(std::fread(&payload[idx*5],1,5,stdin)==5)emit();
}
"""
    if not (OUT/'probe').exists():
        (OUT/'bench.cpp').write_text(src)
        compile_probe(OUT)
    assert (OUT/'bench.cpp').read_text()==src


def audit(s,indices):
    p = root/str(s)
    t,order,seed,digest,[stock] = json.loads((p/'receiver').read_text())
    assert stock[2] and t[6:9]==[450,2550,'dual']
    ref = unpack((p/'reference').read_text())
    assert len(ref)==stock[3]
    n = (p/'audio').stat().st_size//8
    for i in indices:
        truth = word(ref[40*i:40*i+40])
        native = passes(s,i,root,'stock')
        assert native[2]==word(unpack(stock[-1])[40*i:40*i+40])
        words = list(dict.fromkeys([truth,*native]))
        def tx(w):
            data = np.packbits(np.roll((w>>np.arange(40))&1,6)).tobytes()
            assert word(unpack(data.hex()))==w
            return data
        args = [OUT/'probe',t[0],'short',*t[1:9],i,order,'unused','unused']
        env = dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed))
        result = subprocess.run(list(map(str,args)),env=env,check=True,capture_output=True,
                                input=b''.join(map(tx,words)))
        a = np.frombuffer(result.stdout,'f8')
        assert sha256(a[:n]).hexdigest()==digest
        white = a[n:2*n]-a[2*n:3*n]
        sd = np.sqrt(a[5*n])
        y = a[5*n+1:].reshape(len(words)+1,3*n)[:,:n]
        np.testing.assert_array_equal(y[0],a[2*n:3*n])
        np.testing.assert_array_equal(y[0],y[1])
        print(s,i,'lag',grid(s,i,root,'stock').lag,'errors',
              [int(w^truth).bit_count() for w in native],flush=True)
        def gap(x,z):
            d = z-x
            return (d@d-2*(white+y[0]-x)@d)/(2*sd**2)
        for j,w in enumerate(words[1:],2):
            d = y[j]-y[0]
            print('pass',[k for k,r in enumerate(native) if r==w],
                  'clean distance SD',round(np.linalg.norm(d)/(2*sd),3),
                  'observed truth advantage nats',round(gap(y[0],y[j]),3),flush=True)
        for j in (0,1):
            x,z = [y[1+words.index(w)] for w in native[j:j+2]]
            print('step',j,'next advantage nats',round(-gap(x,z),3),flush=True)


if __name__=='__main__':
    prepare()
    audit(5350501,(4,5))
    audit(5351501,(7,8))
