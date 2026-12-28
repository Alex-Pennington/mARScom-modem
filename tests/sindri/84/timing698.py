"""150L synthetic join search after common band limiting. No changes to RX."""
import sys
from pathlib import Path

import numpy as np
from scipy.signal import firwin, hilbert
from split680 import STEP, TURN, waves, decode, require, measure

START = STEP+36*800
FIR = firwin(257, [300,3300], fs=48000, pass_zero=False, window='hamming')


def render(analytic,arm,width,dip):
    t = np.arange(len(analytic)-START)
    sign = np.zeros(len(analytic))
    if arm!='intact':
        sign[TURN:START] = 1
    if arm=='sustained':
        sign[START:] = 1
    elif arm in ('data','probe'):
        sign[START:] = ((t%800)<400)==(arm=='data')
    if width:
        # Integrate the binary phase command over one symbol.
        sign = np.convolve(np.pad(sign,(width//2,width//2-1),mode='edge'),
                           np.ones(width)/width,mode='valid')
    x = (analytic*np.exp(1j*np.pi*sign)).real
    if dip:
        distance = abs((t-5+200)%400-200)
        x[START:] *= 1-.92*np.cos(.5*np.pi*np.minimum(distance/24,1))**2
    y = np.rint(.5*np.convolve(x,FIR,mode='same'))
    require(y.min()>=-32768 and y.max()<32768,'clipping')
    return y.astype('<i2')


def curve(x,lag):
    j = STEP+np.arange(80,572)*400
    scores = []
    for offset in range(-10,11):
        left = j+offset-(lag+1)//2
        a,b = x[left].astype(float),x[left+lag].astype(float)
        scores.append(a@b/np.sqrt((a@a)*(b@b)))
    return min(scores) if lag==1 else max(scores)


def run(stock,tools,out):
    out.mkdir()
    for seed in (6980101,6980102):
        root = out/str(seed)
        root.mkdir()
        _,wav,truth = next(waves(stock,root,seed))
        analytic = hilbert(np.frombuffer(wav[44:],dtype='<i2').astype(float))
        dirs = []
        for arm in ('intact','sustained','data','probe'):
            for width in ((0,) if arm=='intact' else (0,20)):
                for dip in (0,1):
                    d = root/f'{arm}-{width}-{dip}'
                    d.mkdir()
                    y = render(analytic,arm,width,dip)
                    path = d/'audio.wav'
                    path.write_bytes(wav[:44]+y.tobytes())
                    (d/'truth').write_bytes(truth)
                    native = decode(tools/'baseline',d,path,'plain')
                    obs = decode(tools/'stream',d,path,'observe')
                    require(native==obs and (d/'plain.cat').read_bytes()==
                            (d/'observe.cat').read_bytes(),'instrumentation')
                    dirs.append(d)
        for d,(key,off,a,b,_) in zip(dirs,measure(tools/'replay',dirs),strict=True):
            require(str(d)==key,'replay')
            lines = (d/'observe.log').read_text().splitlines()
            require('FALLBACK646' not in lines,'fallback')
            h, = [dict(s.split('=',1) for s in x.split()) for x in lines if x.startswith('file=')]
            seq = [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]
            y = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
            print(seed,d.name,off,a,b,h['stream_ok'],seq,h['stream_bytes'],
                  h['stream_exact'],round(curve(y,1),7),round(curve(y,12),7),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
