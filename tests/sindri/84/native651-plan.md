# I15 · 651 · Does the alternate marker reach native delivery?

December 28, 2026 · Sindri · P0 · Linux x86_64 · Offline synthetic diagnosis of the existing 150L receiver. Use 645 native and 646 observer with 480-sample chunks. Do not change any gate.

Python random.Random seeds 6510101 and 6510102, 300 bytes each. Replace bytes 178–181 with 2d 59 5a b2 and bytes 182–269 with ff. Require no embedded true marker. Use the normal marked transmitter with 0.5 s lead and 1 s tail. For each seed compare intact, sustained polarity reversal at sample 254520 + 1100, the same reversal cut at sample 254520 + 864*800, and a full stepped control toggling only bit zero of payload byte 178 before transmission. Check the step is an exact PCM negation of its intact pair after the transition. The cut must share its full prefix with the stepped recording.

Test whether the reversal causes a passing actual EOM at 178 bytes on either path. Record decoded extent, bit errors, marker type, quality, stream pass, last, EOM, times, finish and fallback separately. Check whether the one-bit control removes the false marker even if inversion persists. Seed two confirms without tuning. Count any wrong pass or extension as adverse. No native change, promotion or regression attribution. Preserve all protections and 49 probe recoveries.
