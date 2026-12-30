# SPDX-License-Identifier: GPL-3.0-or-later
"""Decompose 604fm second-pass changes in shadow, preserving native decisions."""
import anchor604fm as a
from trace604fa import WORDS

# Native training, mask and phase-compensated correlations are saved by word.
# Mask bits 1/2/4 independently substitute those of the zero-deviation arm.
SHADOW = r"""
        struct Snapshot {
            decltype(v) training;
            decltype(used) fingers;
            decltype(corr) correlations;
        };
        static std::vector<Snapshot> stock;
        const long index=(pos-in.start_sym)/(nsym*kWalshLen)-1;
        if (arm604fm==0) {
            if (index==0) stock.clear();
            if (index!=long(stock.size())) throw std::runtime_error("order");
            stock.push_back({v,used,corr});
        } else if (arm604fm==2 && index<long(stock.size())) {
            const auto& s=stock.at(index);
            auto rescore=[&](const auto& v,const auto& used,const auto& corr){
                std::vector<double> coded(nbits),s1,s2;
                /* ORIGINAL */
                return refined;
            };
            int changes=0;
            for (int i=0;i<nsym;++i)
                for (int j=0;j<NF;++j) changes+=used[i][j]!=s.fingers[i][j];
            std::fprintf(stderr,"Cross %ld %d",index,changes);
            for(int k=0;k<8;++k){
                const auto x=rescore(k&1 ? v : s.training, k&2 ? used : s.fingers,
                                     k&4 ? corr : s.correlations);
                std::fprintf(stderr," %010llx",bits604(x));
            }
            std::fputc('\n',stderr);
        }
"""


def instrument(f,replace):
    source=f.read_text()
    start=source.index('        // Use the first codeword as training')
    stop=source.index('        // Deep fades can leave',start)
    code=source[start:stop]
    assert code.count('return;')==1
    code=code.replace('return;', 'throw std::runtime_error("shadow puncture");')
    def before(key,extra):
        replace(f,key,extra+key)
    before('        const bool weak_block = bq < 0.25;',
           r'''        std::fprintf(stderr,"Block %a %d %d\n",bq,alt_wins,int(!pending.empty()));
''')
    before('        // Deep fades can leave a valid Short block boundary',
           '        const auto initial604fa=refined;\n')
    before('        if (weak_block && v != refined) break;',WORDS+r"""
        std::fprintf(stderr,"Gate %d %d\n",
          int(!weak_block && bq<0.32 && ip->input_bits==40 && alt_wins),recovery_delay);
"""+SHADOW.replace('/* ORIGINAL */',code))


def distance(x,y):
    assert len(x)==len(y)
    return (int(x,16)^int(y,16)).bit_count()


def parse(lines):
    arms=[]
    crosses={}
    rates=[]
    for line in lines:
        tag,*v=line.split()
        if tag=='Rate':
            assert int(v[0])==len(arms)
            rates.append(line)
            blocks=[]
            arms.append(blocks)
        elif tag=='Block':
            blocks.append([float.fromhex(v[0]),int(v[1]),int(v[2]),None,None])
        elif tag=='D':
            assert len(v)==3 and blocks[-1][3] is None
            blocks[-1][3]=v
        elif tag=='Gate':
            assert blocks[-1][3] and blocks[-1][4] is None
            blocks[-1][4]=tuple(map(int,v))
        elif tag=='Cross':
            j=int(v[0])
            assert j==len(blocks)-1 and len(arms)==3 and j not in crosses
            xs=v[2:]
            assert len(xs)==8 and xs[0]==arms[0][j][3][1] and xs[7]==blocks[j][3][1]
            crosses[j]=(int(v[1]),xs)
        else:
            raise ValueError(tag)
    assert len(arms)==3
    assert set(crosses)=={j for j,(x,y) in enumerate(zip(arms[0],arms[2]))
                           if x[3] and y[3]}
    return arms,crosses,rates


# Seed -> zero-based target block and total delivered bit errors per arm.
EXPECTED={4805682:(2,[24,17,0]),4902120:(2,[0,0,0]),4805360:(9,[0,0,26]),
          4906171:(9,[0,0,0]),4801671:(6,[8,None,None])}


def audit(seed,ref,rows,trace):
    arms,crosses,rates=parse(trace)
    j,expected=EXPECTED[seed]
    print('seed',seed,flush=True)
    for k,(row,blocks,n) in enumerate(zip(rows,arms,expected)):
        delivered=row[-1]
        assert ''.join(b[3][2] for b in blocks[:row[4]])[:len(delivered)]==delivered
        if n is not None:
            assert row[:4]==[1,1,1,len(ref)*4] and distance(ref,delivered)==n
        else:
            assert row[:4]==[1,1,0,-1] and len(delivered)==60
        print('arm',k,'retained errors',distance(ref[:len(delivered)],delivered),
              'blocks',row[4],len(blocks),flush=True)
        for i,b in enumerate(blocks):
            if i!=j and (seed!=4801671 or i<5):
                continue
            target=ref[10*i:10*i+10]
            errors=[distance(target,x) for x in b[3]] if b[3] and len(target)==10 else None
            print(i,'q',round(b[0],7),'alt,pending',b[1:3],'recovery',b[4],
                  'errors',errors,'disagree',bool(b[3] and b[3][0]!=b[3][2]),flush=True)
    for i,(delta,xs) in crosses.items():
        target=ref[10*i:10*i+10]
        if len(target)==10 and (i==j or len(set(xs))>1):
            print(i,'mask flips',delta,'rescore',[distance(target,x) for x in xs],
                  'classes',[xs.index(x) for x in xs],flush=True)
    return rates


def report():
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(a.Path,a.sys.argv[1:])
        archive,panel=a.audit(root,set(map(int,seen.read_text().split())))
        assert panel==a.FRESH
    cases=[case for case in a.KNOWN+a.FRESH if case[1][0] in EXPECTED]
    assert len(cases)==len(EXPECTED)
    with a.TemporaryDirectory() as tmp:
        d=a.Path(tmp)
        a.build(d/'probe',instrument)
        for case in cases:
            a.run(d,case,archive,audit)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
