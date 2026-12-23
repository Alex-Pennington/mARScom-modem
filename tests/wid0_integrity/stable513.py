# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolated alternate-lost shadow arm. Never change the boundary.
Only nonweak, zero-delay complete payload disagreements. Require a
unique common winner across all nine raw timing points in top 16.
Compare with the four-vote decision on exactly these same positions.
Reject any loss, deterioration, new wrong or null accept.
"""
from short513 import read_candidates,test,ThreadPoolExecutor,json,Path,subprocess,infer,np,profile
from adjacent511 import sub,shutil

def build():
    root = Path('stable513')
    shutil.copytree('replay512',root,ignore=shutil.ignore_patterns('probe','tmp*','*.private'))
    h = root/'m110d/appd_walsh.h'
    s = sub(h.read_text(),'bool eligible=v!=refined && alt_wins;', 'bool eligible=v!=refined && !alt_wins;')
    s = sub(s,'(eligible || idx<=through)', 'eligible')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Istable513','-DM110D_WALSH_FING_THR=2.0',
                    'stable513/bench.cpp','-o','stable513/probe'],check=True)

def select(path,initial,change,votes):
    z,r = read_candidates(path)
    k,s,_,_ = infer(z,np.eye(2))
    winner = int(r['word'][s.argmax()])
    if winner==initial:
        return 'stock',initial
    top,v,_,_,_ = profile(z,k,lambda a:a)
    assert top[0]==s.argmax()
    if np.all(v[:,0,None]>v[:,1:]):
        return 'stable',winner
    return 'veto',initial

def panel(jobs):
    def run(t):
        return test(t,None,selector=select,probe='stable513/probe')
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(run,jobs):print(json.dumps(row),flush=True)

def heldout():
    conditional = [(5122009,5121098,n,'single',8) for n in (5138001,5138002)]
    conditional += [(5136108,5135113,n,'single',3) for n in (5138003,5138004)]
    independent = [(s,s,s,m,3) for s in (5139001,5139002) for m in ('single','null')]
    panel(conditional+independent)

if __name__=='__main__':
    build()
    panel([(5122009,5121098,5134002,'single',8),(5136108,5135113,5137003,'single',3)])
