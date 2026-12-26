# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace-only alternate-Walsh comparison at matched loop states.

The native decision compares alternate correlation before PLL/timing
update with normal after it. Test the same pre/pre and post/post
comparisons at the same symbol without assigning either result to RX.
No path, timing, admission, threshold or recovery change. Authorized
private trace529 archive required, never copied or published.
"""
import argparse,json,os,shutil,subprocess
from collections import Counter
from pathlib import Path
import numpy as np
import eligibility587 as evidence
import provenance585 as base

CPP=r'''
#include "m110d/appd_rx.h"
#include <cstdio>
#include <fstream>
#include <vector>
using namespace m110d;
int main(int argc,char**argv) {
  if(argc!=2)return 2;
  std::ifstream f(argv[1],std::ios::binary|std::ios::ate);
  if(!f)return 3;
  auto n=f.tellg();
  if(n<=0||n%sizeof(double))return 4;
  std::vector<double> v(size_t(n)/sizeof(double));
  f.seekg(0); f.read(reinterpret_cast<char*>(v.data()),n);
  if(!f)return 5;
  auto r=AppDRx(RxOptions{}).run(v,9600);
  bool id=r.wid.waveform==0&&r.wid.interleaver==1&&r.wid.checksum_ok;
  std::printf("%d %d %d %ld %d ",r.acquired,id,r.eom,r.eom_bit,r.blocks_decoded);
  for(unsigned char b:r.bytes)std::printf("%02x",b);
  std::puts("");
}
'''
def once(s,old,new):
    if s.count(old)!=1:raise ValueError('unexpected source anchor')
    return s.replace(old,new)
def build(root,out):
    dst=out/'source'
    if dst.exists():raise ValueError('fresh output directory required')
    shutil.copytree(root/'third_party/m110-modem/src/m110d',dst/'m110d')
    f=dst/'m110d/appd_walsh.h';s=f.read_text()
    s=once(s,'            bool alt = i == nsym - 1;',
           '            bool alt = i == nsym - 1;\n            const double t587=tau,w587=wr;')
    s=once(s,'                alt_wins = aa > an;',r'''                alt_wins = aa > an;
                if (ip->input_bits==40 && std::getenv("SINDRI_BOUNDARY587")) {
                    cplx preN[4],postA[4];
                    walsh_corr(in,pos+(long)i*kWalshLen,off,false,preN,nullptr,w587,t587);
                    walsh_corr(in,pos+(long)i*kWalshLen,off,true,postA,nullptr,wr,tau);
                    double pn=0,pa=0;
                    for(int d=0;d<4;d++) {
                        pn=std::max(pn,std::abs(preN[d]));
                        pa=std::max(pa,std::abs(postA[d]));
                    }
                    std::fprintf(stderr,"ALT587 %ld %.17g %.17g %.17g %.17g %.17g %.17g\n",
                        (pos-in.start_sym)/(nsym*kWalshLen),
                        aa,an,pn,pa,tau-t587,wr-w587);
                }''')
    f.write_text(s);(dst/'probe.cpp').write_text(CPP)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread',
                    '-DM110D_WALSH_FING_THR=2.0','-I'+str(dst),str(dst/'probe.cpp'),
                    '-o',str(out/'probe')],check=True)

def choose(root):
    wrong=[];exact=[]
    for f in sorted(root.glob('*/receiver')):
        try:l,r=evidence.record(f.parent)
        except (ValueError,IndexError,TypeError,OSError):continue
        if not r:continue
        g,bs=r
        if l=='wrong_complete':
            for b in bs:
                if b['errors'][2] and b['mask']:
                    wrong.append((f.parent,g,b['i']))
        elif l=='exact_complete':exact.append((f.parent,g,bs))
    # All outside-eligibility wrong blocks, plus each matching exact
    # control at the same block index. Dedup repeated waveforms.
    sel={}
    for f,g,i in wrong:
        sel.setdefault(f,[]).append(('wrong',i))
        for p,gg,bs in exact:
            if g==gg and i<len(bs):sel.setdefault(p,[]).append(('exact',i))
    return sel

def parse_result(s):
    x=s.strip().split()
    assert len(x) in (5,6),x[:5]
    return [*map(int,x[:5]),(x[5] if len(x)==6 else '')]

def run(root,out):
    sel=choose(root)
    overall=Counter();at_target=Counter();target_detail=[]
    for folder,groups in sel.items():
        _,_,_,_,rows=json.loads((folder/'receiver').read_text());r=rows[0]
        env=dict(os.environ);env.pop('SINDRI_BOUNDARY587',None)
        stock=subprocess.run([out/'probe',folder/'audio'],env=env,capture_output=True,text=True,check=True)
        env['SINDRI_BOUNDARY587']='1'
        audit=subprocess.run([out/'probe',folder/'audio'],env=env,capture_output=True,text=True,check=True)
        assert stock.stdout==audit.stdout,'instrumentation changed receiver'
        got=parse_result(stock.stdout)
        # Archive comparison: one native receiver result, bitwise payload
        # and native endpoint/count. No raw values included in output.
        same=got==[*r[:5],r[-1]]
        overall['waveforms']+=1;overall['receiver_match_archive']+=same
        if not same:continue
        parsed={}
        for ln in audit.stderr.splitlines():
            p=ln.split()
            if len(p)!=8 or p[0]!='ALT587':continue
            i=int(p[1]);aa,an,pn,pa,dt,dw=map(float,p[2:])
            assert i not in parsed
            parsed[i]=dict(mixed=aa>an,pre=aa>pn,post=pa>an,
                ratios=[aa/max(an,1e-300),aa/max(pn,1e-300),pa/max(an,1e-300)],
                dt=dt,dw=dw)
        for i in range(r[4]):
            q=parsed.get(i)
            if q is None:overall['missing_trace']+=1;continue
            m=np.fromfile(folder/f'stock.{i}',dtype='<f8',count=7)
            if q['mixed']!=bool(m[6]):overall['archive_alt_mismatch']+=1;continue
            overall['committed_blocks']+=1
            overall['pre_flip']+=q['pre']!=q['mixed']
            overall['post_flip']+=q['post']!=q['mixed']
        for kind,i in sorted(set(groups)):
            at_target[kind+'_requested']+=1
            q=parsed.get(i)
            m=np.fromfile(folder/f'stock.{i}',dtype='<f8',count=7)
            if q is None or q['mixed']!=bool(m[6]):at_target[kind+'_missing']+=1;continue
            at_target[kind+'_matched']+=1
            for rule in ('mixed','pre','post'):
                at_target[kind+'_'+rule+'_alt']+=q[rule]
            for rule in ('pre','post'):
                at_target[kind+'_'+rule+'_flip']+=q[rule]!=q['mixed']
            if kind=='wrong':
                target_detail.append(dict(block=i,quality_band='eligible' if .25<=m[5]<.32 else 'outside',
                    alt=q['mixed'],pre=q['pre'],post=q['post'],ratios=q['ratios'],
                    timing_step=q['dt'],frequency_step=q['dw']))
    return dict(overall=dict(overall),at_target=dict(at_target),wrong_boundary=target_detail)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (out/'probe').is_file():build(a.root.resolve(),out)
    print(json.dumps(run(a.archive.resolve(),out),sort_keys=True,indent=2))
if __name__=='__main__':main()
