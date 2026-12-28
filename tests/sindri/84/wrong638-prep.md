# I17 — 638 selected short-equalizer wrong-content provenance, preparation

**December 27, 2026 · Next · Sindri · P0.** No decode was run for I17 in
637. Distinct from I16's correct prefixes and transport completion.
Original [ARM report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8026147889)
identifies file V-Q543 and live V-Q401 new wrong accepts; the
[x86 reference report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8045635851)
identifies `T-B-1200S-awgn-+4-70001.brain.hfchansim` on file/live.
Exact historical master hashes and matched receipts are still missing.
Keep the reported regressions and short rejection open; don't infer
cross-platform equality from case names or totals.

## Recovered public inputs and verified pins

Verified original
[study definitions at merged pin](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/2297da12d052a861427c5309ec6fdec8434dc7dd/workloads/mars-suite/m110a-study):
pins.json, plan.py, render.py, receivers.py. Stock modem
`5c4f4722a19e0683be2f62ba05fc14476335211d`, study observer
`cd6a88d9beb198eaedd1e46adff424537677ac2b`, experiment
`4293d72c332445a03887b10cc13cab26ef305287`. Use the actual study build
and variant switch, not a guess at the current short branch.

Downloaded the public
[Paul matrix extension](https://github.com/user-attachments/files/36494390/110a-matrix-extension.zip)
from pins.json. Archive SHA-256 matched
`28e6700e1703f8ec82040e75abbbaf1edbedbf6d4470a26dd4ae0a27086a679f`.
Selected generator members checked against frozen manifest:
- reproduce/matrix.py: `c4278156921e0853006595e502fdfed9d180f7c957fa3768e4a87c4530cac0b6`
- reproduce/base-cases.csv: `5fe6a9c1e15c69831b5f1c520d54c400b58728f0360fbd1823bc793eee69039e`
- reproduce/rules.json: `e086e2e36b14cc299a8b1c8439159de87e6792319d43eb4ad411bd435f9683e4`

Derive named V rows from plan.py using the pinned base operating points:
`V-Q401.mars.m110d_chan`: 2400S, 512 bytes, +16 dB, fading
2 ms/2 Hz, payload seed 160401, channel seed 260401.
`V-Q543.kg7hf.m110d_chan`: 2400S, 512 bytes, +20 dB, fading
2 ms/2 Hz, payload seed 160543, channel seed 260543.
The payload is SHAKE256 ASCII `m110a-c4-v1/payload/<seed>`, 512 bytes.
Q401 is the first actionable public case; Q543 needs the exact KG7HF
transmitter (`kg7hf/waveform-generator` pin
`8a1c44095d47ca3beef0c6e3eb56896532af359a`, see pins and build protocol).
The Brain historical waveform remains blocked on authorized export; do
not substitute a guessed transmitter or simulator and call it a replay.

## Next bounded action

Before outcomes, freeze a driver and the stock and actual short build
commands from the pinned study files, record each build/source/tree.
Generate Q401 once with stock TX and archive matrix.clean_source
(normalization and padding). Use render.py modern exactly: float
Kaiser coefficients from pinned kaiser.txt, 48 kHz→9.6 kHz quantized
PCM, native m110d_chan with `--seed 260401 --snr 16 --noise-bw 3000
--path 0:0:2.0 --path 2.0:0:2.0 lo.wav hi.wav`, no clipping and equal
length, pinned FIR upsample back to 48 kHz. Record clean/master/PCM,
payload, FIR and adapter hashes; compare original receipt hashes when
available; otherwise call this regenerated, not architecture-identical
historical proof. Match the study NumPy 2.2.6 if available; current local
2.3.5 is explicitly a possible input-parity difference. Do not run a large
ledger, a historical H panel, or existing cluster submission.

Two independent frozen new seed groups (payload/channel IDs 6380101/
6381101 and 6380102/6381102), same 2400S +16 dB 2 ms/2 Hz condition,
with identical per-seed TX and clean twins. One independent null.
Use a single rendered master within each paired variant and each
rate-appropriate profile adapter, with native MF and ML (actual station
paced loopback), native and read-only trace outputs. No tuning from
the selected case or fresh outcomes. Record acquisition, first divergent
block boundaries, alignment, equalizer span/geometry and soft/decoded
bits, EOM provenance, quality checks, private final verdict, delivery
and fallback. Score payload after capture, separately complete/wrong,
wrong overlap, missing/extra, exact gains/losses and no new wrongs.
Verify complete trace identity or do not attribute. If input cannot
be reproduced or no fresh discriminator appears, retain I17 open and
advance I18 rather than claim a fix. Candidate gate requires independent
fresh benefit and zero new wrongs/lost exact, regression/interoperability
and 49 probe recoveries protected before ARM submission. No change of
production policy or completed workloads.
