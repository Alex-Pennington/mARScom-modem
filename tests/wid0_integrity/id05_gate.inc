// SPDX-License-Identifier: GPL-3.0-or-later
// Offline experiment only. Called after a normal checked preamble succeeds.
            if (read_checked_preamble(lk, rt)) {
                r = rt;
                if (!id05_enable || lk.c->nfix != 9 || rt.wid.raw != 0 ||
                    !rt.wid.checksum_ok || rt.wid_votes < 2 ||
                    interleaver_params(0, 0) || !interleaver_params(0, 1))
                    return true;
                id05_tried = true;
                // Do not perturb the checked read on a failed hypothesis.
                AppDRx probe(*this);
                RxResult candidate = r0;
                probe.lock_on(lk, candidate);
                probe.id05_record = true;
                const bool ok = probe.read_preamble(candidate, true);
                probe.id05_record = false;
                id05_frames = probe.id05_frames;
                id05_raw = probe.id05_raw = candidate.wid_votes ? candidate.wid.raw : -1;
                if (!ok || !candidate.wid.checksum_ok || candidate.wid.raw != 17 ||
                    candidate.wid_votes != int(id05_frames.size()) || id05_frames.size() < 2)
                    return true;
                long previous = -32;
                for (const auto& frame : id05_frames) {
                    if (frame.m <= previous || frame.raw != 17 ||
                        (frame.m + frame.count + 1) * probe.sf_len_ != probe.data_start_sym_)
                        return true;
                    previous = frame.m;
                }
                if (id05_frames.back().count != 0) return true;
                *this = std::move(probe);
                id05_pass = true;
                r = candidate;
                return true;
            }
