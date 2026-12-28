# I15 · 647 · First-block persistence

December 28, 2026 · Sindri · P0 · diagnostic continuation of [646](votes646-results.md). Compare native 150L file and 480-sample streaming against identical inputs with the 646 observer. No changes to receiver behavior.

Use random.Random seeds 6470101 and 6470102, 200 bytes each. Repeat the 646 clean, full reversal, marker-free 179-byte, clipped two-block and −1.75 dB controls with these new payloads. Negate PCM starting 1.375 data frames after sample 254520 and keep reversed or restore at 33.375, 151.375 or 273.375. Pair the sustained case with the same additive noise as the noisy control (negate the signal before adding noise). Also turn at 6.375 for a sustained and a 33.375-return control. Each frame spans 800 samples. Count all 24 inputs. Keep each seed separate. Do not pool paths as independent trials.

Hypothesis: the four later five-frame votes at 64, 128, 192 and 256 all opposing the initial sign identify inverted first blocks without flagging exact controls, even after a return. Test this against emitted data, including transient and later wrong blocks. Record contiguous opposition and check the votes precede release. Measure the first 686 decided bits before flush at both offsets under native and fixed +2 dB demapping, plus the estimate from negated equalized symbols at unchanged offset. Check whether weights alone change any prefix. Keep codec-only effects separate from accepted bytes.

Fail a proposed guard on any passing wrong block it misses, exact loss, accepted corruption or false extension. Preserve legal marker-free bytes, all gates and 49 Appendix C recoveries. A flag alone cannot establish completion or justify a flip. No candidate, Pi request or field rate implied.
