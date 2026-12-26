# SPDX-License-Identifier: GPL-3.0-or-later
"""Matched-state center vs prior-active RAKE Walsh boundary evidence.

No changes to receiver decisions. Code-family evidence only; maximize
over four dibits within each family, never rank a disputed codeword.
Test true terminal and penultimate code positions on disjoint retained
exact controls. Compare the two previously identified gate-bypass
wrong blocks as diagnostic targets. No private data in stdout.
"""
import argparse,json,os,shutil,subprocess
from collections import Counter
from pathlib import Path
import numpy as np
import eligibility587 as evidence
import boundary587 as b

def build(root,out):
    dst=out/'source'
    if dst.exists():raise ValueError('fresh output directory required')
    shutil.copytree(root/'third_party/m110-modem/src/m110d',dst/'m110d')
    f=dst/'m110d/appd_walsh.h';s=f.read_text()
    # At this anchor A, pw, g, h, wr, tau are all pre-loop-update,
    # the active set already selected independently of current hypotheses.
    s=b.once(s,'            // Neighbouring correlations train the second pass.',r'''
            if(ip->input_bits==40 && i>=nsym-2 && std::getenv("SINDRI_RAKE588")) {
                // Compare families on exactly the same timing/frequency
                // and active receiver finger support. No state update.
                cplx opp[4];
                std::array<cplx,NF*4> other;
                walsh_corr(in,pos+(long)i*kWalshLen,off,!alt,opp,nullptr,wr,tau);
                walsh_corr_rake(in,pos+(long)i*kWalshLen,off,!alt,other.data(),wr,tau);
                double c[2]={0,0},energy[2]={0,0},coherent[2]={0,0};
                int active=1;
                for(int o=0;o<NF;o++)if(o!=R&&pw[o]>fing_min)++active;
                for(int fam=0;fam<2;fam++) {
                    const bool own=(bool(fam)==alt);
                    const cplx* v=own?A.data():other.data();
                    const cplx* center=own?acc:opp;
                    for(int d=0;d<4;d++) {
                        c[fam]=std::max(c[fam],std::norm(center[d]));
                        double e=std::norm(center[d]);
                        cplx z=center[d]*std::conj(h);
                        for(int o=0;o<NF;o++)if(o!=R&&pw[o]>fing_min) {
                            e+=std::norm(v[size_t(o)*4+d]);
                            z+=v[size_t(o)*4+d]*std::conj(g[o]);
                        }
                        energy[fam]=std::max(energy[fam],e);
                        coherent[fam]=std::max(coherent[fam],std::norm(z));
                    }
                }
                std::fprintf(stderr,"RAKE588 %ld %d %d %.17g %.17g %.17g %.17g %.17g %.17g\n",
                    (pos-in.start_sym)/(nsym*kWalshLen),int(alt),active,
                    c[0],c[1],energy[0],energy[1],coherent[0],coherent[1]);
            }
            // Neighbouring correlations train the second pass.''')
    f.write_text(s);(dst/'probe.cpp').write_text(b.CPP)
    subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-DM110D_WALSH_FING_THR=2.0',
                    '-I'+str(dst),str(dst/'probe.cpp'),'-o',str(out/'probe')],check=True)

def choose(root):
    old=b.choose(root);targets={p:g for p,g in old.items()if any(k=='wrong' for k,i in g)}
    choices={};rest=[]
    for f in sorted(root.glob('*/receiver')):
        if f.parent in old:continue
        try:l,r=evidence.record(f.parent)
        except (ValueError,IndexError,TypeError,OSError):continue
        if l!='exact_complete':continue
        g,bs=r
        # Deterministic one earliest control per new settings group, then
        # fill to five distinct waveforms. No RAKE evidence used.
        if g not in choices:choices[g]=f.parent
        else:rest.append(f.parent)
    controls=list(choices.values())[:5]
    controls+=(rest[:5-len(controls)])
    assert len(set(controls))==5
    return targets,controls

def run(root,out):
    targets,controls=choose(root);outcomes=Counter();target_rows=[]
    for folder in [*targets,*controls]:
        _,_,_,_,rows=json.loads((folder/'receiver').read_text());r=rows[0]
        env=dict(os.environ);env.pop('SINDRI_RAKE588',None)
        stock=subprocess.run([out/'probe',folder/'audio'],env=env,capture_output=True,text=True,check=True)
        env['SINDRI_RAKE588']='1'
        audit=subprocess.run([out/'probe',folder/'audio'],env=env,capture_output=True,text=True,check=True)
        assert stock.stdout==audit.stdout
        got=b.parse_result(stock.stdout);outcomes['waveforms']+=1
        if got!=[*r[:5],r[-1]]:outcomes['archive_receiver_mismatch']+=1;continue
        outcomes['archive_receiver_match']+=1
        for ln in audit.stderr.splitlines():
            p=ln.split()
            if len(p)!=10 or p[0]!='RAKE588':continue
            i,alt,active=map(int,p[1:4]);values=np.array(list(map(float,p[4:]))).reshape(3,2)
            if i>=r[4]:continue  # only structural positions of committed blocks
            wins=values[:,1]>values[:,0]
            if folder in targets:
                if ('wrong',i) not in targets[folder]:continue
                target_rows.append(dict(block=i,terminal=bool(alt),active=active,
                    alt_wins=[bool(w) for w in wins],ratios=(values[:,1]/np.maximum(values[:,0],1e-300)).tolist()))
            else:
                key='terminal' if alt else 'penultimate'
                outcomes[key+'_positions']+=1
                outcomes[key+'_multi_active']+=active>1
                for arm,win in zip(('center','energy','coherent'),wins):
                    outcomes[key+'_'+arm+'_correct']+=bool(win)==bool(alt)
                    outcomes[key+'_'+arm+'_gain']+=bool(win)==bool(alt) and bool(wins[0])!=bool(alt)
                    outcomes[key+'_'+arm+'_loss']+=bool(win)!=bool(alt) and bool(wins[0])==bool(alt)
    return dict(coverage=dict(outcomes),wrong_target_positions=target_rows)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (out/'probe').is_file():build(a.root.resolve(),out)
    print(json.dumps(run(a.archive.resolve(),out),sort_keys=True,indent=2))
if __name__=='__main__':main()
