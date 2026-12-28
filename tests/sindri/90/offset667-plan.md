# 667 · Does D12L corruption require a turn across a mini-probe?

December 28 · Sindri · P0 I21 · [Prior evidence](shift656-results.md)

Use 6670201 and 6670202, fresh 240-byte payloads on the pinned [656](shift656.py)
fade path. Compare the original 400-sample phase turn at 31766 with one
delayed by 640 input samples into data. Include the matching amplitude dip
at each position, intact and 120-byte controls. Score both paths separately.
Check alignment from the actual start, frame length 384 symbols, probe
length 24 symbols at 2400 baud, input rate 8000 Hz. Require no ramp
overlap with probe 20 or 21 in the delayed case. The phase stays reversed
after the ramp. This is not a probe-free recording.

Compare marker bit, detected mode, checksum, bytes, error span, re-encode
agreement and first unequal tracker timing against each dip. Reject a
requirement for direct probe overlap if a delayed ramp delivers wrong
bytes with the true marker while its dip is exact and probe 20 timing
matches. Distinguish rejection from exact success. Stop on invalid
controls. Count seeds as independent, paths and offsets as paired.
No rate estimate, RF, Pi transfer, production change or application verdict.
Zero wrongs, extensions or losses allowed for any candidate.
