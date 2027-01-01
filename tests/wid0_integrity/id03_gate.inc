// SPDX-License-Identifier: GPL-3.0-or-later
// In the temporary decode_payload() after the supported-mode checks.
// probe_gain reads the K chip centres through at(), including interpolation.
        const double first = spos(data_start_sym_, phase_offset_);
        const double last = spos(data_start_sym_ + wp->K - 1, phase_offset_);
        id03_last = last;
        if (opt_.id03_guard && !(first >= 0 && last <= double(y_.size()) - 1)) {
            ++id03_wait;
            r.end_by_input = true;
            r.payload_skip_reason = "first probe incomplete";
            return;
        }
