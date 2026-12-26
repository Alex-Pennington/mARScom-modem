#pragma once

namespace appc::research {

// The offline simulator selects this per worker. Normal receivers leave it false.
extern thread_local bool qam_feedback_variance;
extern thread_local bool calibrated_6400_short_gate;
extern thread_local bool calibrated_busy_6400_short_gate;
extern thread_local bool overlap_eom_fill;
extern thread_local bool overlap_eom_lookahead;
extern thread_local bool terminal_fill_eom;
extern thread_local bool disjoint_eom_lookahead;
extern thread_local bool busy_sync_override;
extern thread_local double busy_sync_threshold;
extern thread_local bool busy_probe_assist;

}  // namespace appc::research
