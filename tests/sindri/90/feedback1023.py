"""Separate feed-forward and feedback projections at 150S repeat sites."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from phase1020 import instrument, observe, encode
from probe1022 import main


def trace(h):
    instrument(h)
    f = h.parent.parent/'equalizer/dfe.h'
    assert sha256(f.read_bytes()).hexdigest()=='8e69e0d55776fee7b6250d7ba7ab60defbcb892a603c1f40ec1a9d29f2a95b27'
    assert sha256(f.with_name('frame_dfe.h').read_bytes()).hexdigest()==(
        '357dfe666153e19ff1381208bfde6b26c2d343eb89ee9b040391572138f55f99')
    s = f.read_text()
    key = '        complex_t decision = base;'
    assert s.count(key)==1
    f.write_text('#include <cstdio>\n'+s.replace(key,r'''
        if(step==4){
            const int center = config_.ff_taps/2;
            complex_t ff{},fb{};
            for(int i=0;i<config_.ff_taps;i++) ff+=ff_taps_[i]*ff_delay_[ff_tap_index(i)];
            for(int i=0;i<config_.fb_taps;i++)
                fb+=fb_taps_[i]*fb_delay_[(fb_idx_-i-1+config_.fb_taps)%config_.fb_taps];
            if(ff+fb!=output) std::abort();
            const auto raw=ff_delay_[ff_tap_index(center)];
            std::fprintf(stderr,"F1023");
            for(auto z:{raw,raw*ff_taps_[center],ff,fb,output,base})
                std::fprintf(stderr," %a %a",double(z.real()),double(z.imag()));
            std::fputc('\n',stderr);
        }
''' +key))


def parse(key,lines,truth,v,rows):
    raw = np.array([float.fromhex(s.split()[1]) for s in lines if s.startswith('Q1019 ')])
    mapping, = [[int(j) for j in s.split()[1:]] for s in lines if s.startswith('MAP1019 ')]
    assert sorted(mapping)==list(range(720)) and 0<=rows.size-len(raw)<720
    frame,z,order,signs,scale,snr,offset,_ = observe(key,lines,raw,mapping,rows.size,
                                                     np.array([1-2*b for b in encode(truth)]),v)
    assert np.array_equal(np.pad(np.clip(raw,-127,127).astype(int),(0,rows.size-len(raw)))[order],rows)
    vals = np.array([[float.fromhex(v) for v in s.split()[1:]] for s in lines if s.startswith('F1023 ')])
    assert vals.shape==(len(z),12) and offset==0,(key,vals.shape,len(z),offset)
    q = vals[:,::2]+1j*vals[:,1::2]
    rot = q[:,:5]*q[:,5:].conj()/abs(q[:,5:])
    np.testing.assert_allclose(rot[:,4],z,atol=1e-6,rtol=1e-6)
    return frame,order,signs,rot,scale,raw


def analyze(key,lines,truth,v,rows):
    frame,order,signs,rot,_,_ = parse(key,lines,truth,v,rows)
    sites = [1416,1417]
    target = order[sites].ravel()
    assert frame[target].tolist()==[286,287,258,259,269,276,277,277]
    x = rot[target,:].real*signs[sites].repeat(4)[:,None]
    print(key,'neg',(x<0).sum(0),'flip + to -',sum((x[:,2]>0)&(x[:,4]<0)),
          'flip - to +',sum((x[:,2]<0)&(x[:,4]>0)),
          'sums',x.reshape(2,4,5).sum(1).round(5),flush=True)
    if key.endswith('-intact'):
        assert (x[:,[1,2,4]]>0).all()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    dest = Path(sys.argv[3])
    dest.mkdir(mode=0o700)

    def save(key,lines,truth,v,rows):
        (dest/key).write_text('\n'.join(x for x in lines if x.startswith(
            ('F1023 ','Q1019 ','SYM1020 ','MAP1019 '))))
        analyze(key,lines,truth,v,rows)

    with TemporaryDirectory() as d:
        main(Path(sys.argv[1]).resolve(),Path(d),Path(sys.argv[2]),trace,save)
