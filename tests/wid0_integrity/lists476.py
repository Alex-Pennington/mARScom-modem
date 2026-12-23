# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc list coverage for paired wrongs on 4760002. No receiver labels."""
from span476 import Path,sub,shutil,subprocess,fixture

def main():
    root=Path('lists476')
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'        std::vector<int> v = viterbi_tb(s1, s2, code);',r'''        auto audit=[&](char pass){
            if(use_predict || ip->input_bits!=40)return;
            int i=(outbits.size()+pending.size())/40;
            if(i!=1 && i!=4)return;
            walsh_visit_paths(s1,s2,code,[&](const auto& w){
                unsigned long long word=0;
                for(int k=0;k<40;k++)word=word*2+w[(k+34)%40];
                std::fprintf(stderr,"%d %c %010llx\n",i,pass,word);
            });
        };
        audit('A');
        std::vector<int> v = viterbi_tb(s1, s2, code);''')
    s=sub(s,'        auto refined = ip->input_bits',"""        audit('B');
        auto refined = ip->input_bits""")
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ilists476','-DM110D_WALSH_FING_THR=2.0',
                    'lists476/bench.cpp','-o','lists476/probe'],check=True)
    for mode,block,errors in [('dual',1,16),('single',4,4)]:
        p=subprocess.run(['lists476/probe','4760002','short','-3','-75','-20','1','6',
                          '300','2700',mode,'10'],capture_output=True,text=True,check=True,timeout=240)
        ref,_,stock=p.stdout.splitlines()
        assert ref==fixture(4760002) and stock.split()[:5]==['0','1','1','1','240']
        assert (int(ref,16)^int(stock.split()[-1],16)).bit_count()==errors
        word=int(ref[10*block:10*block+10],16)
        for arm in 'AB':
            words=[int(x.split()[-1],16) for x in p.stderr.splitlines() if x.startswith(f'{block} {arm} ')]
            assert len(words)==1536
            print(mode,block,arm,len(set(words)),words.count(word),min((word^a).bit_count() for a in words))
if __name__=='__main__':main()
