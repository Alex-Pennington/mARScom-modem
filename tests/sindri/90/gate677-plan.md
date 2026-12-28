# 677 · Do trimmed probes explain 150S accepted wrongs?

December 28 · P0 I22 · Sindri · No receiver change

The [stock block gate](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L1108-L1146)
compares the better of the all-frame equivalent SNR and the trimmed
estimate minus 3.25 dB with 0.5 dB. A wrong early pass with the
all-frame score already above threshold falsifies trimming as a
necessary cause. Log both branches and verify their maximum reproduces
each native decision. No change to the gate.

Trace block 7 on the matched clean and unsaturated noisy mixtures of
[676](level676-plan.md), using seeds 6700101 and 6760101 for retained
PCM parity. Use two disjoint seeds 6770101 and 6770102. Include controls
with the same RMS but zero transmitted signal contribution inside the
nominal block (noise replacement). Do not infer complete absence of
information across filtered edges. No phase step. Keep false EOM and
no-marker cases separate. Compare early errors and whole and stream final
decisions. Require no wrong passes, extensions or valid losses.
