# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate union training from coverage on fixed missing words and controls."""
from best604ap import np,best,union,rescore,digits
from exposed603bf import observe,change,build,run,pack,image,MANIFEST,json,Path,sys,TemporaryDirectory

TARGETS = {4803830:9,4802302:4,4905275:1,4803156:1,4904881:0,4906350:9}


def instrument(s):
    key = '        auto mid603 = refined;'
    return change(observe(s),key,r'''
        if(ip->input_bits==40 && !use_predict && !weak_block && bq<0.32 && alt_wins){
            std::fprintf(stderr,"Data604 %ld %d %d",pos-nsym*kWalshLen,int(NF),int(ip->increment));
            for(int i=0;i<40;i++)for(int o=0;o<NF;o++){
                std::fprintf(stderr," %d",int(used[i][o]));
                for(int d=0;d<4;d++){
                    auto z=corr[i][o*4+d];
                    std::fprintf(stderr," %a %a",z.real(),z.imag());
                }
            }
            std::fputc('\n',stderr);
        }
'''+key)


def trained(corr,used,teacher):
    labels = digits(teacher[None])[0]
    return best(rescore(corr,used,labels))


def measure(corr,used,words,truth):
    first,refined,a,b,stock = words
    mask = union(used)
    np.testing.assert_array_equal(trained(corr,used,first),refined)
    np.testing.assert_array_equal(trained(corr,mask,first),a)
    np.testing.assert_array_equal(trained(corr,mask,refined),b)
    third = trained(corr,mask,stock)
    oracle = trained(corr,mask,truth)
    native = trained(corr,used,truth)
    return [int((w!=truth).sum()) for w in (stock,a,b,third,oracle,native)]


def capture(log,arm,j,truth):
    stage = [l.split() for l in log if l.startswith('Stage 0 ')][j]
    assert stage[2] in [l.split()[2] for l in log if l.startswith('Entered 0 ')]
    line, = [l.split() for l in log if l.startswith('Data604 '+stage[2]+' ')]
    assert int(line[3])==11
    x = np.array(list(map(float.fromhex,line[4:]))).reshape(40,int(line[2]),9)
    corr = x[:,:,1::2]+1j*x[:,:,2::2]
    used = x[:,:,0].astype(bool)
    values = list(map(int,stage[-5:]))
    assert values[-1]==pack(arm[-1],j)
    words = (np.array(values)[:,None]>>np.arange(40))&1
    target = (pack(truth,j)>>np.arange(40))&1
    return corr,used,words,target


def report(root,d):
    files = image(root,MANIFEST)
    build(d,instrument)
    found = {}
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for t,truth,pair in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                if t[0] in TARGETS:
                    assert t[0] not in found
                    found[t[0]] = order,t,truth,pair[0]
    for seed,j in TARGETS.items():
        order,t,truth,raw = found[seed]
        with TemporaryDirectory() as tmp:
            _,(_,ref,(arm,)),log = run(t[:-1]+['0'],order,Path(tmp)/'wave',exe=d/'probe')
        assert ref==truth and arm==raw[:8]+raw[-1:]
        corr,used,words,target = capture(log,arm,j,ref)
        np.savez(d/f'{seed}.npz',corr=corr,used=used,words=words,target=target)
        print(seed,j,measure(corr,used,words,target),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
