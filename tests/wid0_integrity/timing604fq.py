# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the exact sample coordinates under the reciprocal word 9 index swap."""
from train604fn import a, instrument, audit, parse, distance

READ=r"""
        const double read604fq=spos(sym_pos,tau+phase_offset_);
        if (trace604fq)
            std::fprintf(stderr,"Read %ld %a %a %a %a\n",
                         long(sym_pos)-data_start_sym_,spos(sym_pos),tau,phase_offset_,read604fq);
        return at(read604fq);
"""
MASK=r"""
            if(pos==in.start_sym+9*40*kWalshLen) {
                unsigned int mask=0;
                for(int o=0;o<NF;++o) if(used[i][o]) mask|=1u<<o;
                std::fprintf(stderr,"Mask %d %u\n",i,mask);
            }
"""


def tap(f,replace):
    instrument(f,replace)
    key='struct WalshInput {'
    replace(f,key,'inline bool trace604fq=false;\n'+key)
    key='            walsh_corr_rake(in, pos + (long)i * kWalshLen, off, alt, A.data(), wr, tau);'
    replace(f,key,'            trace604fq=(pos==in.start_sym+9*40*kWalshLen);\n'+key+
            '\n            trace604fq=false;')
    key='            const double gs = std::sqrt(gn) + 1e-12;'
    replace(f,key,MASK+key)
    replace(f.with_name('appd_rx.h'),'return at(spos(sym_pos, tau + phase_offset_));',READ)


def index_grid(samples,masks,rate,origin):
    assert len(samples)==40*46 and len(masks)==40
    grid={}
    for i in range(40):
        start=(9*40+i)*32
        cells=samples[46*i:46*(i+1)]
        assert masks[i]&(1<<7) and 0<=masks[i]<32768
        for offset,(n,pos,tau,phase,actual) in enumerate(cells,-7):
            assert n==start+offset and (tau,phase)==cells[0][2:4]
            assert abs(pos-(origin+n*4*rate))<1e-9
            assert abs(actual-(pos+phase+tau))<1e-9
            grid[i,offset]=(pos,tau,phase,actual)
    return grid


def compare(seed,ref,rows,lines):
    plain=[]
    grids=[]
    for line in lines:
        tag,*vals=line.split()
        if tag=='Read':
            samples.append((int(vals[0]),*map(float.fromhex,vals[1:])))
        elif tag=='Mask':
            assert int(vals[0])==len(masks) and len(samples)==46*(1+len(masks))
            masks.append(int(vals[1]))
        else:
            if tag=='Rate':
                samples,masks=[],[]
                grids.append((samples,masks,float.fromhex(vals[2]),float.fromhex(vals[3])))
            plain.append(line)
    rates=audit(seed,ref,rows,plain)
    _,crosses,_=parse(plain)
    n,xs=crosses[9]
    expected=[0,0,24,26,0,0,7,26] if seed==4805360 else [0]*8
    assert [distance(ref[90:100],x) for x in xs]==expected
    assert [xs.index(x) for x in xs]==([0,0,2,3,0,0,6,3] if seed==4805360 else [0]*8)
    assert n==(19 if seed==4805360 else 1)
    stock,half,zero=[index_grid(*g) for g in grids]
    print('entry nominal tau phase actual',stock[0,0],half[0,0],zero[0,0])
    def gap(i,o):
        return stock[i,o][-1]-zero[i,o][-1]
    diffs=[]
    for i,(x,y) in enumerate(zip(grids[0][1],grids[2][1])):
        for o in range(-7,8):
            if (x^y)&(1<<(o+7)):
                assert o
                diffs.append((gap(i,o),gap(i,o+31)))
                print('index',i,o,'first and last',*diffs[-1])
    assert len(diffs)==n
    all_gaps=[gap(i,0) for i in range(40)]
    print('entry gap',gap(0,0),'centers',min(all_gaps),max(all_gaps),
          'changed range',min(map(min,diffs)),max(map(max,diffs)),flush=True)
    return rates


def report():
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(a.Path,a.sys.argv[1:])
        archive,panel=a.audit(root,set(map(int,seen.read_text().split())))
        assert panel==a.FRESH
    cases=[case for case in a.KNOWN if case[1][0] in (4805360,4906171)]
    assert len(cases)==2
    with a.TemporaryDirectory() as tmp:
        d=a.Path(tmp)
        a.build(d/'probe',tap)
        for case in cases:
            a.run(d,case,archive,compare)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
