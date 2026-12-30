# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind first-pass training proposals crossed with two correlation frames."""
from collections import Counter
import toggle604fp as p
from toggle604fp import a, t

OPTIONS=r"""
        if ((pos-in.start_sym)/(nsym*kWalshLen)-1==word604fp){
            /* LAMBDA */
            if(rescore(v,used,corr)!=initial604fa) throw std::runtime_error("self");
            if(viterbi_tb(input1,input2,code)!=v) throw std::runtime_error("training");
            auto emit=[&](const char* label,const std::vector<int>& training){
                const auto native=rescore(training,used,corr);
                const auto flat=rescore(training,used,raw604fr);
                std::fprintf(stderr,"%s %010llx %010llx %010llx\n",label,
                             bits604(training),bits604(native),bits604(flat));
            };
            emit("Self",v);
            walsh_visit_paths(input1,input2,code,[&](const std::vector<int>& path){
                emit("Option",path);
            });
        }
"""


def build(dest):
    instrument=t.instrument
    def observe(f,replace):
        instrument(f,replace)
        key='        std::vector<std::array<cplx, NF * 4>> corr(nsym);'
        replace(f,key,key+'\n        decltype(corr) raw604fr(nsym);')
        key='            const cplx compensate = std::polar(1.0, -carrier_phase);'
        replace(f,key,'            std::copy(A.begin(),A.end(),raw604fr[i].begin());\n'+key)
        key='        std::vector<int> v = viterbi_tb(s1, s2, code);'
        replace(f,key,'        const auto input1=s1,input2=s2;\n'+key)
    with a.patch.object(p,'SHADOW',OPTIONS),a.patch.object(t,'instrument',observe):
        p.build(dest)


def summarize(target,options):
    assert len(target)==10 and len(options)==1536
    assert len({row[0] for row in options})==1536
    assert all(len(row)==3 and all(len(x)==10 for x in row) for row in options)
    # Wire order starts with the six terminal bits that identify the state.
    assert Counter(int(row[0][:2],16)>>2 for row in options)=={i:24 for i in range(64)}
    def stats(words):
        counts=Counter(words)
        return len(counts),min(t.distance(target,x) for x in counts),counts[target],max(counts.values())
    return [stats(words) for words in zip(*options)]


def audit(seed,j,ref,row,trace):
    assert j==2 and row[:4]==[1,1,1,len(ref)*4]
    blocks=[]
    options=[]
    controls=[]
    for line in trace:
        tag,*v=line.split()
        if tag=='Block':
            blocks.append(None)
        elif tag=='D':
            assert blocks[-1] is None and len(v)==3
            blocks[-1]=v
        elif tag=='Gate':
            continue
        elif tag in ('Option','Self'):
            assert len(blocks)==j+1
            (options if tag=='Option' else controls).append(tuple(v))
        else:
            raise ValueError(tag)
    assert ''.join(b[-1] for b in blocks[:row[4]])[:len(ref)]==row[-1]
    target=ref[20:30]
    assert (row[-1]!=ref)==(seed in p.WRONG)
    self,=controls
    assert list(self[:2])==blocks[j][:2] and self[1]==row[-1][20:30]
    stats=summarize(target,options)
    assert all(o==self for o in options if o[0]==self[0])
    print(seed,'input/native/flat self errors',[t.distance(target,x) for x in self],
          'distinct/minimum/exact/mode',stats,'self listed',self in options,
          'common exact',sum(x==y==target for _,x,y in options),flush=True)


def report():
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(a.Path,a.sys.argv[1:])
        archive,panel=p.choose(root,set(map(int,seen.read_text().split())))
        assert panel==p.FRESH
    with a.TemporaryDirectory() as tmp,a.patch.object(p,'audit',audit):
        d=a.Path(tmp)
        build(d/'probe')
        for case in p.FRESH:
            p.run(d,case,archive)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
