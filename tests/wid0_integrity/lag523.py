# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual template delays on the same two words and sample grid.
Run after order523. No timing, list or decision changes in the decoder."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from order523 import root, target, change, run, show

work=Path('lag523-fixed')


def build():
    work.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(root/d,work/d)
    shutil.copyfile(root/'bench.cpp',work/'bench.cpp')
    h=work/'m110d/appd_walsh.h'
    s=h.read_text()
    start=s.index('    for (int i = 0; i < channels; ++i) {',s.index('struct ChipGroup'))
    end=s.index('    const int alignments',start)
    fill=change(s[start:end],'base + path * delay','base + path * lag')
    fill=change(fill,'group.samples.resize(std::max(0, end - group.start));',
                'group.samples.assign(std::max(0, end - group.start),cplx{});')
    s=s[:start]+'    auto fill=[&](int lag){\n'+fill+'    };\n    fill(delay);\n'+s[end:]
    s=change(s,'            if(cv<=0)',r'''
            for(int lag=delay-1;lag<=delay+1;lag++){
                fill(lag);
                for(auto word : {initial,best.second}){
                    score(word);
                    std::fprintf(stderr,"grid %d %d",lag,int(word==best.second));
                    for(int j=0;j<3;j++)
                        std::fprintf(stderr," %.17g",explained[j]/energy[j]);
                    for(int j=-1;j<=1;j++)
                        std::fprintf(stderr," %.17g",predict(word,j));
                    std::fprintf(stderr,"\n");
                    if(lag==delay){
                        for(int j=0;j<3;j++)
                            std::fwrite(received[j].data(),sizeof(cplx),count,grid_file);
                        std::fprintf(stderr,"size %d %d %d %d\n",count,first/stride,
                                     kWalshLen*in.sps/stride,guard/stride);
                    }
                    std::fwrite(a.data(),sizeof(cplx),count,grid_file);
                    std::fwrite(b.data(),sizeof(cplx),count,grid_file);
                }
            }
            fill(delay);
            if(cv<=0)''')
    h.write_text(s)
    bench=work/'bench.cpp'
    bench.write_text(change(bench.read_text(),'inline int draw_order;',
        '#include <cstdio>\n#include <string>\ninline int draw_order;\ninline std::FILE* grid_file;').replace(
        'draw_order=std::stoi(argv[12]);','''draw_order=std::stoi(argv[12]);
    grid_file=std::fopen((std::string(argv[14])+".grid").c_str(),"wb");
    if(!grid_file)return 5;'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{work}','-DM110D_WALSH_FING_THR=2.0',
                    work/'bench.cpp','-o',work/'probe'],check=True)


def held(train,test,y,first,width,guard):
    k=np.arange(len(y))
    errors=np.zeros(40)
    for i in range(40):
        lo=i*width-first
        hi=lo+width
        use=((k>=lo-2*width)&(k<hi+2*width)&((k<lo-guard)|(k>=hi+guard)))
        evaluate=(k>=lo)&(k<hi)
        gain,_,rank,_=np.linalg.lstsq(train[use],y[use],rcond=None)
        assert rank==2
        err=y[evaluate]-test[evaluate]@gain
        errors[i]=np.vdot(err,err).real
    return errors/(np.vdot(y,y).real+1e-12)


def analyze(t,order):
    with TemporaryDirectory(dir=work) as folder:
        path=Path(folder)/'audio'
        result=run(t,order,path,exe=work/'probe')
        digest,row,events=result
        print(t[0],*show(result)[:4],flush=True)
        assert sum(e.startswith('edit ') for e in events)==1
        lag=int(events[0].split()[2])
        sizes=[list(map(int,e.split()[1:])) for e in events if e.startswith('size ')]
        assert len(sizes)==2 and sizes[0]==sizes[1]
        count,*settings=sizes[0]
        raw=np.fromfile(str(path)+'.grid',np.complex128).reshape(18,count)
        templates=np.stack([raw[:4],raw[[7,8,12,13]],raw[14:]]).reshape(3,2,2,count).transpose(0,1,3,2)
        y=raw[4:7]
        np.testing.assert_array_equal(y,raw[9:12])
        grid=np.array([list(map(float,e.split()[3:])) for e in events
                       if e.startswith('grid ')]).reshape(3,2,2,3)
        original=events[0].split()
        np.testing.assert_allclose(grid[1,1,1]-grid[1,0,1],list(map(float,original[5:])),
                                   atol=1e-11,rtol=0)
        assert abs(grid[1,1,0].max()-grid[1,0,0].max()-float(original[3]))<1e-11
        np.testing.assert_array_equal(templates[0,:,:,0],templates[2,:,:,0])
        for i in range(3):
            for j in range(2):
                check=[1-held(templates[i,j],templates[i,j],v,*settings).sum() for v in y]
                np.testing.assert_allclose(check,grid[i,j,1],atol=1e-11,rtol=0)
        print('delay',lag,'score rows measured lag -1/0/+1, columns timing -1/0/+1')
        print('fit',grid[:,1,0]-grid[:,0,0],'held',grid[:,1,1]-grid[:,0,1])
        for k,method in enumerate(('fit','held')):
            z=grid[:,:,k]
            print(method,'best lag and timing for original/proposal',
                  [np.unravel_index(a.argmax(),a.shape) for a in (z[:,0],z[:,1])],
                  'best gap',z[:,1].max()-z[:,0].max())
        for i in range(3):
            for j in range(3):
                errors=[held(templates[i,b],templates[j,b],y[1],*settings) for b in (0,1)]
                gap=errors[0]-errors[1]
                print('train/eval',lag+i-1,lag+j-1,'delta',round(gap.sum(),8),
                      'wins',int((gap>0).sum()),'min',gap.argmin(),round(gap.min(),8),
                      'max',gap.argmax(),round(gap.max(),8))
        return grid


if __name__=='__main__':
    if not work.exists():
        build()
    analyze(target,1)
