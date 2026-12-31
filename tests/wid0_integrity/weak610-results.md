# 610 · Pulse blanking did not repair a weak message

December 31 · Sindri · preliminary offline · I01 / D07 · cycle 2 of 2.
**Park the blanker.** The [frozen test](pulse610-results.md#next-check)
changed only the pilot seeds and nominal SNR. At −3 dB there was no
wrong delivery on which to demonstrate prevention. Reopen on independent
evidence of pulse-caused wrong messages with correct ordinary controls.

| SHORT input | Matched pairs | Stock exact | Trial exact | Blanker active | Wrong EOM, either arm |
|---|---:|---:|---:|---:|---:|
| Disturbed | 8 | 7 | 7 | 8 | 0 |
| Same channel without impulses | 8 | 7 | 7 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 |
| Noise | 2 | — | — | 0 | 0 |

Both arms delivered 16/18 exact signals (88.9%). No exact gains, losses,
changed fragments or markers, wrongs prevented or introduced. Seed
26124002 stopped after the same five correct bytes, with and without
impulses in both arms. Each identified the waveform, decoded one block
and returned no EOM. Keep this separate from corrupt completed messages
and retain it as a no-pulse control. The noise inputs triggered acquisition
only, with no identification, block, bytes or EOM. The blanker zeroed
1,870 samples across eight inputs. Thread CPU for 20 pairs was 8.965 s
stock and 8.806 s trial including detection. Peak process RSS was 15.5 MiB
shared by both arms. Timing varies. Eight matched seeds cannot establish
safety, speed or a dB shift. No production change or ARM submission.

## Reproduction

Follow the [cycle 1 build](pulse610-results.md#reproduction) through
order523.build() in a new temporary directory. Then run

~~~sh
python3 -B "$PYTHONPATH/weak610.py" order523 weak
python3 -B -m unittest test_weak610 test_pulse610
~~~

[Runner](weak610.py) · [tests](test_weak610.py). Require the table,
the same shared miss and a stop for no exact repair. Independent byte,
length and marker checks agreed. The executable matched cycle 1 byte
for byte. All 20 waveforms were distinct from one another and from
244 historical 605–610 pilot inputs. No panel replay is needed to rescore.

~~~sh
python3 -B -c 'import weak610 as w; w.report(w.Path("weak/results"))'
~~~
