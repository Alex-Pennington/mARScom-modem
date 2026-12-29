# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze timing and compare RAKE masks and training on accepted WID 0 words."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from common604 import change, run, reduced, bits
from disjoint604e import image, MANIFEST, cases
from train603c import closed, encode, rake

DEST = Path('masks604h')
TRACE = r'''
        if(!use_predict && nsym==40){
            for(int k=0;k<2;k++){
                auto soft=blk;
                if(k==1){
                    for(int i=0;i<40;i++){
                        double m[4]{};
                        for(int o=0;o<NF;o++) if(used[i][o])
                            for(int d=0;d<4;d++) m[d]+=std::norm(corr[i][4*o+d]);
                        soft[2*i]=(std::max(m[0],m[1])-std::max(m[2],m[3]))/kWalshLen;
                        soft[2*i+1]=(std::max(m[0],m[2])-std::max(m[1],m[3]))/kWalshLen;
                    }
                }
                auto c=coded, x=s1, y=s2;
                for(int n=0;n<nbits;n++) c[n]=soft[(n*ip->increment)%nbits];
                if(!depuncture(c,ip->input_bits,*wp,x,y))std::abort();
                auto copy=viterbi_tb(x,y,code);
                if(!k && copy!=v) std::abort();
                std::fprintf(stderr,"H604 ");
                for(int bit:copy) std::fputc('0'+bit,stderr);
                std::fputc('\n',stderr);
            }
            for(int i=0;i<40;i++){
                std::fprintf(stderr,"D604 %a %a %a %a",blk[2*i],blk[2*i+1],
                             rescored[2*i],rescored[2*i+1]);
                for(int o=0;o<NF;o++){
                    std::fprintf(stderr," %d %d",int(used[i][o]),int(post604[i][o]));
                    for(int d=0;d<4;d++){
                        auto z=corr[i][4*o+d];
                        std::fprintf(stderr," %a %a",z.real(),z.imag());
                    }
                }
                std::fputc('\n',stderr);
            }
        }
'''


def build():
    shutil.copytree('order523',DEST,ignore=shutil.ignore_patterns('probe'))
    h = DEST/'m110d/appd_walsh.h'
    marker = '        std::vector<std::array<bool, NF>> used(nsym);'
    s = change(h.read_text(),marker,marker+'\n        auto post604=used;')
    key = '            double mw[4];'
    s = change(s,key,'            for(int o=0;o<NF;o++) post604[i][o]=o==R || pw[o]>fing_min;\n'+key)
    key = '        // Deep fades can leave a valid Short block boundary'
    h.write_text(change(s,key,TRACE+key))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-Imasks604h','-DM110D_WALSH_FING_THR=2.0',
                    DEST/'bench.cpp','-o',DEST/'probe'],check=True)


def record(order,row):
    with TemporaryDirectory() as tmp:
        _,replica,log = run(row[0],order,Path(tmp)/'wave',exe=DEST/'probe')
    assert replica==reduced(row)
    digits = [s.split()[1] for s in log if s.startswith('H604 ')]
    first = np.array([list(s[-6:]+s[:-6]) for s in digits],int).reshape(-1,2,40)
    data = np.array([[float.fromhex(v) for v in s.split()[1:]] for s in log
                     if s.startswith('D604 ')]).reshape(len(first),40,154)
    assert len(first)==row[2][0][4] and np.isfinite(data).all()
    np.savez_compressed(DEST/str(row[0][0]),data=data,first=first)


def inputs(data,first,word):
    x = data[:,4:].reshape(40,15,10)
    pre,post = x[:,:,0].astype(bool),x[:,:,1].astype(bool)
    corr = x[:,:,2::2]+1j*x[:,:,3::2]
    a,b,c,d = ((abs(corr)**2)*post[:,:,None]).sum(axis=1).T/32
    energy = np.column_stack((np.maximum(a,b)-np.maximum(c,d),np.maximum(a,c)-np.maximum(b,d)))
    np.testing.assert_allclose(energy,data[:,:2],atol=1e-10,rtol=1e-10)
    assert np.array_equal(first[0],np.array(list(word[0]),int))
    soft = rake(corr,pre,encode(first[0]))
    np.testing.assert_allclose(soft,data[:,2:4].ravel(),atol=1e-10,rtol=1e-10)
    refined = closed(soft)
    assert np.array_equal(refined,np.array(list(word[1]),int))
    return corr,pre,post,refined


def check(root,traces,cache):
    for order,row in cases(image(root,MANIFEST),3,1,3):
        seed = row[0][0]
        words = json.loads((traces/str(seed)).read_text())
        if not cache:
            record(order,row)
        truth = np.array(list(bits(row[1])),int)
        with np.load(DEST/f'{seed}.npz') as z:
            for i,(data,first,word) in enumerate(zip(z['data'],z['first'],words,strict=True)):
                corr,pre,post,refined = inputs(data,first,word)
                target = truth[40*i:40*(i+1)]
                if len(target)<40:
                    continue
                if np.array_equal(refined,target) and (seed not in (4809503,4905287) or i not in (0,1,2,4,7)):
                    continue
                def err(v):
                    return int(sum(v!=target))
                def fit(mask,training):
                    return err(closed(rake(corr,mask,encode(training))))
                left,right = pre.copy(),pre.copy()
                left[:,6],right[:,8] = True,True
                print(seed,i,int((pre!=post).sum()),err(first[0]),err(refined),
                      [err(first[1]),fit(pre,first[1]),fit(post,first[0]),fit(left,first[0]),
                       fit(right,first[0]),fit(pre,refined),fit(pre,target)],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    cache = sys.argv[3:]==['cached']
    if not cache:
        build()
    check(Path(sys.argv[1]),Path(sys.argv[2]),cache)
