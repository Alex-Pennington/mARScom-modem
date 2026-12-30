# SPDX-License-Identifier: GPL-3.0-or-later
"""Force observed selection sets at each use, leaving word-entry state native."""
from unittest.mock import patch
from split604fc import e, masks

LOAD = r"""
            const bool transfer604=(family604>=0 && pos==in.start_sym+2560);
            unsigned char bank604[80][15]={};
            if (transfer604) {
                auto file=std::fopen(std::getenv(family604 ? "DONOR604FC" : "SELF604FC"),"rb");
                if(!file || std::fread(bank604,1,sizeof(bank604),file)!=sizeof(bank604))
                    throw std::runtime_error("mask bank unavailable");
                std::fclose(file);
            }
"""


def modify(f,replace):
    with patch.object(e,'SET',''):
        e.modify(f,replace)
    key='        for (int i = 0; i < nsym; i++) {\n'+e.STATE
    replace(f,key,LOAD+key)
    key='            const double fing_min = kFingThr * srt[srt.size() / 2];'
    replace(f,key,key+'''
            auto pick604=[&](int use,int o) {
                if(transfer604 && (!family604 || (family604 & use)))
                    return bank604[2*i+(use==4)][o]!=0;
                return pw[o]>fing_min;
            };''')
    key='if (o == R || !(pw[o] > fing_min)) continue;'
    for n,spaces in [(1,16),(4,20)]:
        replace(f,'\n'+' '*spaces+key,'\n'+' '*spaces+f'if (o == R || !pick604({n},o)) continue;')
    replace(f,'used[i][o] = o == R || pw[o] > fing_min;',
            'used[i][o] = o == R || pick604(2,o);')


def sets(blocks):
    states=blocks[2][0]+blocks[3][0][:1]
    return [masks(a,b) for a,b in zip(states,states[1:])]


def bank(rows):
    return bytes(int(j in group) for pair in rows for group in pair for j in range(-7,8))


def report():
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                           'start(2)-128,low.end(),y.begin()+start(2)-128')
    with e.TemporaryDirectory() as tmp:
        d=e.Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        saved={m:e.collect(d,m,128) for m in (1,3)}
        assert saved[1][0][2][:8832*8]==saved[3][0][2][:8832*8]
        assert saved[1][0][2][18944*8:]==saved[3][0][2][18944*8:]
        assert saved[1][1][-1][0]==saved[3][1][-1][0]
        selection={m:sets(saved[m][1][-1][1]) for m in saved}
        for m in saved:
            (d/f'128-{m}.bin').write_bytes(bank(selection[m]))
        for j,(a,b) in enumerate(zip(selection[1],selection[3])):
            if a!=b:
                print('symbol',j,'pre/post',a,b,flush=True)
        for m in saved:
            result,trials,flat=e.collect(d,m,128,4-m)
            assert result==saved[m][0] and flat==saved[m][2]
            assert trials[0]==trials[-1]==saved[m][1][-1]
            own=trials[-1][1]
            donor=saved[4-m][1][-1][1]
            assert e.distance(own[2][4],donor[2][4])==[20,13,13]
            for k in range(8):
                b=trials[k][1]
                assert b[:2]==own[:2] and b[2][0][0]==own[2][0][0]
                delta=e.distance(b[2][4],donor[2][4])
                print(m,k,delta,'other changes',
                      [i for i in range(3,10) if b[i][4][-1]!=own[i][4][-1]],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
