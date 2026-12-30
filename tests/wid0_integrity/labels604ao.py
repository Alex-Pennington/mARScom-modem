# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-decision training contrast. The receiver never reads the reference."""
from rank604an import Path,sys,np,kit,pack,cases,build,replay,inspect,count,EXPECTED,TARGETS
from rank604an import instrument as native
from list514 import digits

RANKS = {(29126412,3):(203,188),(29126415,0):(3,2),(29126415,4):(304,800),
         (29126416,2):(1,1),(29126417,0):(13506,5184)}


def instrument(f):
    native(f)
    k = '            std::fprintf(stderr,"Coherent %d",int(flat604));'
    kit.replace(f,k,r'''
            std::fprintf(stderr,"Training %d %d",int(flat604),int(NF));
            for(int b:v) std::fprintf(stderr," %d",b);
            for(int b:interleaved) std::fprintf(stderr," %d",b);
            for(int i=0;i<40;i++){
                for(int o=0;o<NF;o++){
                    std::fprintf(stderr," %d",int(used[i][o]));
                    for(int d=0;d<4;d++){
                        auto z=corr[i][o*4+d];
                        std::fprintf(stderr," %a %a",z.real(),z.imag());
                    }
                }
            }
            std::fputc('\n',stderr);
'''+k)


def rescore(corr,used,labels):
    assert corr.shape==(*used.shape,4) and len(labels)==len(corr)==40
    m = np.zeros((40,4))
    for i in range(40):
        gain = np.zeros(used.shape[1],complex)
        weight = 0
        for j in range(max(0,i-8),min(40,i+9)):
            if i==j:
                continue
            w = 9-abs(i-j)
            gain += w*corr[j,:,labels[j]]
            weight += w
        for o in np.flatnonzero(used[i]):
            m[i] += (corr[i,o]*gain[o].conjugate()).real/weight
    a,b,c,d = m.T
    return np.column_stack((np.maximum(a,b)-np.maximum(c,d),
                            np.maximum(a,c)-np.maximum(b,d))).ravel()


def parse(log,i,j):
    def fields(tag):
        return [l for l in log if l.startswith(f'{tag} {i} ')][j].split()[2:]
    fields0 = fields('Training')
    nf = int(fields0[0])
    first = np.array(list(map(int,fields0[1:41])))
    labels = digits(first[None])[0]
    encoded = np.array(list(map(int,fields0[41:121]))).reshape(40,2)
    np.testing.assert_array_equal(labels,encoded@[2,1])
    raw = np.array(list(map(float.fromhex,fields0[121:]))).reshape(40,nf,9)
    corr = raw[:,:,1::2]+1j*raw[:,:,2::2]
    used = raw[:,:,0].astype(bool)
    scores = rescore(corr,used,labels)
    ref = np.array(list(map(float.fromhex,fields('Soft')[1:])))
    np.testing.assert_allclose(scores,ref,atol=1e-10,rtol=1e-12)
    return corr,used,labels,scores


def capture(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'training',instrument)
    for name,blocks in TARGETS.items():
        if name=='control2':
            continue
        row = list(dict(cases())[name])
        for level in (-3,8):
            row[1] = level
            base,_ = replay(d,d/'baseline',row)
            actual,log = replay(d,d/'training',row)
            assert base==actual
            _,truth,(a,b) = actual
            assert a==b and a[:4]==(1,1,1,len(truth)*4)
            assert (int(truth,16)^int(a[-1],16)).bit_count()==(EXPECTED[name] if level==-3 else 0)
            for j in blocks:
                ref = pack(truth,j)
                for i in range(2):
                    expected = RANKS[row[0],j][i] if level==-3 else 1
                    assert inspect(log,i,j,ref,a[4])==expected
                    corr,used,labels,scores = parse(log,i,j)
                    bits = (ref>>np.arange(40))&1
                    assert count(bits,scores)==expected
                    clean = digits(bits[None])[0]
                    rank = count(bits,rescore(corr,used,clean))
                    print(row[0],level,j,i,int((labels!=clean).sum()),expected,rank,flush=True)
                    np.savez(d/f'{row[0]}-{level}-{j}-{i}.npz',corr=corr,used=used,
                             labels=labels,bits=bits,rank=rank,scores=scores)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    capture(Path(sys.argv[1]).resolve())
