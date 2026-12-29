"""Check late 300S interval replay against actual stream record boundaries."""
from pathlib import Path
import sys
import tempfile

import length783
from trace784 import capture, compare, edit, observe, trace, unpack


def instrument(root):
    edit(root/'third_party/m110-modem/api/modem_rx.cpp',[
        ('const auto v = S.codec->block_viterbi_input(soft);','''
        if(S.blocks_fed==0){
            MultiModeInterleaver obs(S.codec->config().interleaver);
            std::vector<soft_bit_t> lo(720),hi(720);
            for(size_t i=0;i<720;i++){lo[i]=i%100;hi[i]=i/100;}
            lo=obs.deinterleave(lo);
            hi=obs.deinterleave(hi);
            std::vector<int> p;
            for(size_t i=0;i<720;i++) p.push_back(100*hi[i]+lo[i]);
            '''+trace('perm','p')+'}'),
        ('r.last = last;',trace('release','std::vector<int>{int(b),int(S.blocks_fed),int(from),int(to),int(r.passes),int(last)}')
         +trace('record','r.data'))])
    observe(root)


def inspect(core,truth,pair,h,d):
    compare(core,pair,h,d)
    p,=d['perm']
    assert core.sha(' '.join(map(str,p)).encode())=='8c66ec6723e6c893a059b70429dc19288cedcbf6c15f22945a0882954539861b'
    soft=[[row[i] for i in p] for row in d['stream_soft'][:12]]
    assert [core.combine(list(zip(p,row))) for row in soft]==d['stream_in'][:12]
    rows=d['release']
    assert bytes(sum(d['record'],[]))==pair[1]
    assert len(rows)==int(h['blocks']) and all(x[4] for x in rows)==int(h['blocks_pass'])
    for i,(b,fed,left,right,ok,last) in enumerate(rows):
        assert b==i and last==(i==len(rows)-1)
        assert left==180*i//8 and right==min(180*(i+1)//8,len(pair[1]))
        if i<10:
            assert fed==i+2
            assert d['stream_pre'][fed-1][8*left:8*right]==unpack(pair[1][left:right])
    stock=d['stream_pre'][11]
    assert stock[:1920]==unpack(pair[1][:240])
    alt,actions,end=core.replay(soft,p)
    ref=unpack(truth)
    assert len(alt)==len(stock)==2126
    delta=core.changes(stock[:1920],alt[:1920])
    def errors(bits):
        return {i for i in range(1920) if bits[i]!=ref[i]}
    def bad_passes(bits):
        bad=errors(bits)
        return [b for b,_,l,r,ok,_ in rows if ok and any(8*l<=k<8*r for k in bad)]
    return (len(pair[1]),h['stream_ok'],rows[9:],actions,core.marker(stock),end,
            len(errors(stock)),len(errors(alt)),len(errors(alt)-errors(stock)),
            min(delta,default=-1),bad_passes(stock),bad_passes(alt))


def run(root,core):
    for seed in (7850201,7850202,7860201,7860202):
        for label,truth,pair,h,d in capture(root,seed,core.signals):
            print(seed,label,*inspect(core,truth,pair,h,d),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        length783.build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root)
        instrument(root)
        sys.path.insert(0,tmp)
        import core
        run(root,core)
