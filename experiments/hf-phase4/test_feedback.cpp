#include "api/probe_feedback.h"
#include <cassert>
#include <limits>

int main() {
    using namespace m110a;
    struct Verdict {
        bool success = true, eom_sequence = true;
        int mode = 1;
        std::vector<int> data{1};
        double block_quality_min_db = 14, block_quality_threshold_db = 12.5, quality_db = 17;
    };
    Verdict s, r;
    assert(!prefer_retry(s,r));
    r.block_quality_min_db++;
    assert(prefer_retry(s,r));
    r.eom_sequence = false;
    assert(!prefer_retry(s,r));
    r.eom_sequence = true;
    r.data.clear();
    assert(!prefer_retry(s,r));
    r.data = {1};
    r.quality_db--;
    assert(!prefer_retry(s,r));
    r.quality_db++;
    r.mode = 2;
    assert(!prefer_retry(s,r));
    r.mode = 1;
    r.block_quality_min_db = 14.05;
    assert(!prefer_retry(s,r));
    s.block_quality_min_db = 26.5;
    assert(!marginal_file(s));
    FeedbackControl g;
    g.policy = FeedbackPolicy::Guarded4800;
    assert(g.weight(1,1,4) == 1);
    assert(g.weight(10,1,1) == 1);
    g.policy = FeedbackPolicy::ProbeGuided;
    assert(g.weight(0,0,0) == 1);
    assert(g.weight(0,0,2) == 0);
    assert(g.weight(.25,1,2) == 1);
    assert(g.weight(.50,1,2) == .5);
    assert(g.weight(.75,1,2) == 0);
    assert(g.weight(std::numeric_limits<double>::quiet_NaN(),1,2) == 0);
    g.stats = std::make_shared<FeedbackStats>();
    using C = std::complex<double>;
    std::vector<C> old{0,1,0,1,0,1}, rx{0,1,0,0,0,1};
    std::vector<C> m{1,1,1,1,1,1};
    std::vector<double> v(6,0);
    auto tap = [](size_t,int) { return C(1); };
    limit_feedback(g,1,3,2,1,0,{0,1,0,1,0,1},rx,old,tap,m,v);
    assert(m[0]==C(1) && m[2]==C(0) && m[3]==C(1) && m[4]==C(1));
    assert(v[2]==1 && v[3]==0 && v[4]==0);
    assert(g.stats->frames==2 && g.stats->reduced==1);
    m[2] = C(1);
    limit_feedback(g,1,2,2,1,0,{0,1,0,1,0,1},rx,old,tap,m,v,.98);
    assert(m[2] == C(.98) && std::abs(v[2] - .0396) < 1e-12);
    g.policy = FeedbackPolicy::ProbeOnly;
    limit_feedback(g,0,3,2,1,0,{0,1,0,1,0,1},rx,old,tap,m,v);
    for (int i=0; i<6; ++i) {
        assert(m[i]==C(i%2));
        assert(v[i]==1-i%2);
    }
}
