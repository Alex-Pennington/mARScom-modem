# SPDX-License-Identifier: GPL-3.0-or-later
"""Screen only. Require >=2 distinct net winning seeds, no exact losses,
new wrong deliveries, extra single/null declarations or null accepts.
No high-SNR regressions. Count raw acquisition separately from delivery.
"""
from delay_trace import build,run,cases,concurrent,json
rule=r"""
        if(!path_delay && selected){
            strongest=0.30*profile[radius];
            for(int d=1-radius;d<radius;d++){
                int i=d+radius;
                double peak=profile[i];
                if(std::abs(d)<2*sps_-1 || peak<=strongest ||
                   peak<=profile[i-1] || peak<=profile[i+1])continue;
                if(selected==2){
                    double strength=0;
                    int count=0;
                    for(long sf:recovery_frames_){
                        std::vector<cplx> z;
                        double a=corr_at(spos(sf)+d,fixed_chips_,&z);
                        cplx sum=0;double total=0;
                        for(auto v:z){sum+=v;total+=std::abs(v);}
                        double score=a*std::abs(sum)/(total+1e-12);
                        strength+=score;
                        count+=score>=0.12;
                    }
                    if(count<2 || strength<0.14*recovery_frames_.size())continue;
                }
                strongest=peak;path_delay=d;
            }
        }
"""
def trial(job):
    t,m=job
    return [t,m,run(t,m,'012',False)[0]]
if __name__=='__main__':
    build(False,rule)
    for t in cases:print(trial((t,'dual')),flush=True)
    jobs=[((seed,snr,75*k,20*k),m) for seed in range(4640001,4640033)
          for snr,m in [(-3,'dual'),(-3,'single'),(-3,'null'),(8,'dual')]
          for k in (1,-1) if m!='null' or k==1]
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('delay.jsonl','w') as f:
        for row in pool.map(trial,jobs):print(json.dumps(row),file=f,flush=True)
