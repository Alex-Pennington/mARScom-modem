"""Integer certificate against common uncapped repeat weights across timings."""
import sys

from check822 import check
from rival821 import read, encode, require
from weights686 import score


def verify(path,center,prior):
    check(path,center,prior)
    vectors = {}
    for r in read(path):
        b = r['blocks'][7]
        raw = b['raw822']
        bits = encode(b['snapshot']['truth'])[1260:1440]
        groups = [[x*(1-2*a) for x in raw[i*4:i*4+4]] for i,a in enumerate(bits)]
        equal,v = score(groups,(1,1,1,1))
        directed,w = score(groups,(0,43310,35868,20822))
        center_fit = score(groups,(16135,31677,34464,17724))[0]
        late_fit = score(groups,(0,41236,41834,16930))[0]
        print(r['task'],equal,directed,v,w,center_fit,late_fit)
        if r['task'].endswith('pure'):
            require(min(equal,directed,center_fit,late_fit)>0,'clean control')
        elif 'early' in r['task']:
            require(equal==186,'early witness')
        elif 'late' in r['task']:
            require(late_fit==6684,'late witness')
        else:
            require(center_fit==513504,'center witness')
        if r['task'].endswith('late-noise'):
            vectors['late'] = v
        if r['task'].endswith('early-noise'):
            vectors['early'] = w
    combined = [24*x+y for x,y in zip(vectors['late'],vectors['early'],strict=True)]
    require(combined==[-578,-51,-134,-46] and max(combined)<0,'certificate')
    print('certificate',combined)


if __name__=='__main__':
    verify(*sys.argv[1:])
