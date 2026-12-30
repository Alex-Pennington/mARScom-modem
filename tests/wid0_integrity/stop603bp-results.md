# 603bp · Both arms stop at the same weak third word

December 30 · Sindri · P0 I20 · Preliminary [stop check](prefix603bo-results.md#next-check-603bp).
**Keep the weak stop.** At −5 dB on 30126302, both arms reach
zero-based word 2 at symbol 4288. The alternate boundary wins,
but mean correlation is 0.19022914623 below the 0.25 threshold.
No prior word is pending. First and refined decisions disagree.
The rejected word has 25 bit errors after refinement on both arms.
The input limit did not end decoding.

Stock and prediction release two words with 0 and 24 versus 0 and
20 errors, reproducing [603bo](prefix603bo-results.md). At +8 dB
both return all 48 bytes exactly with an EOM at bit 384 in the
11-block reconstruction. The last block starts at 13376 and has
correlation 0.920131796235. The [observer](stop603bp.py) verifies
the full marker, returned bits, waveform and normalized outputs
against order523. Same seed across levels. No population estimate.

After [603bf setup](exposed603bf-results.md), use a fresh probe
directory and require exact decisions and correlations within 0.000001.

~~~sh
python3 -B "$PYTHONPATH/stop603bp.py" stop603bp
~~~

## Remaining I20 gap

Close the stop-location question on this fragment. Both outputs
remain damaged before the stopping word. Do not repeat this seed
or the 603bn set. The marker-conditioned warning still needs
independent successful three- or four-byte ending repairs with
measured stock overwrite, paired exact outputs and no false flag.
Resume that check when disjoint exposed evidence becomes available.
