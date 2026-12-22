# WID 0 SHORT recovery admission · December 22, 2026

Keep factor 2 and production recovery unchanged. These are local simulations. The earlier issue #34 replay uses a different candidate.

## Two +8 dB failures

Native output matched instrumented stock. Both blocks passed the weak-block floor of 0.25 but exceeded the strict recovery ceiling of 0.32. The boundary decision compares the maximum alternate Walsh magnitude with the maximum normal magnitude on the last symbol. It does not check EOM.

| Seed / zero-based block | Quality | Alternate vs normal | First → refined bit errors | EOM |
|---|---:|---|---|---:|
|4640014− / 4|0.3922722|11.93575 < 14.05563|0 → 21|464|
|4640021+ / 2|0.4005292|14.39509 > 7.23186|0 → 15|304|

Only the indicated block was changed in the diagnostic. Each cell reports remaining payload bit errors. All EOM positions were correct.

| Seed | Stock | Bypass quality ceiling | Bypass boundary | Bypass both | Keep first pass |
|---|---:|---:|---:|---:|---:|
|4640014|21|21|21|21|0|
|4640021|15|0|15|0|0|

On 4640014 both checks blocked admission independently. Even after both were lifted, the delay was zero and no list was searched. On 4640021 the ceiling alone blocked recovery. With delay −10 the transmitted word was present, ranked first and won at 0.654564812. These are attribution tests. They do not justify forcing a known block or lag in operation.

## Receiver-only tests

Freeze at 0e00c489. For SHORT disagreements in [0.32, 0.42), Q extends recovery subject to the usual boundary and delay checks. P preserves the first word if the closed trellis on first-pass soft bits agrees. F also requires the same word from the closed trellis on the sum of the two sets of soft bits after equalizing their absolute sums. Q repaired only 4640021. P and F repaired both selected messages.

Fresh matched cases use signs ±75 Hz with corresponding ±20 ppm, 9600 Hz, 300–2700 Hz filtered equal nominal 1 ms spaced paths with 0.5 Hz fading. Single retains one fading path. Null uses the same filtered noise alone once per seed. Count each seed once for independence. No veto. Cells show exact/wrong/missing.

| Cases | Stock, Q and F (each) | P |
|---|---|---|
|4650001–64 dual +8|128/0/0|128/0/0|
|First 32 dual −3|30/8/26|28/7/27|
|First 16 single +8|31/1/0|31/1/0|
|First 16 single −3|11/3/18|9/5/18|
|First 16 noise|0/0/16|0/0/16|
|4660001–128 dual +8|255/1/0|255/1/0|

P changed exact to wrong on dual 4650019+ and 4650021+, single 4650003+ and 4650012+. It changed dual 4650028− from wrong to missing. Q and F had zero paired class changes. No rule passed the two-distinct-gain and zero-regression screen. The 256-case extension was added after observing a perfect initial +8 dual baseline. No retuning. Reverse arm order reproduced all five changed cases and the extension failure. Dual checks also matched native stock classification.

## A separate recovery failure

4660100− at +8 dB, block 2, quality 0.2901388, alternate won, delay −10. Both first and refined decisions had zero errors. The correct candidate ranked third at 0.075933417. The winning score 0.080543204 introduced seven wrong bits. This is direct evidence of a ranking loss in this case. It differs from both bypasses. The prior triple-agreement protection repaired it on replay. Treat the discovery as diagnostic.

Fresh protection test, 4670001–4670048, both signs at +8 and first 16 at −3. Both receivers returned 96/0/0 and 18/3/11 respectively with no paired class changes. No independent gain. Next measure how often recovery overwrites three agreeing words, including beneficial corrections. Log score margins and fit on held-out symbols before considering a rule. Preserve the stock weak-block and boundary safeguards.

## Reproduction

Use scripts at 51c6532c on the research branch with dca8e9586885960c457e2ebf9ec98e56e0521f5b as source. In a fresh directory run generate.py with pinned source root, call candidate_trace.build(), run admission.py, admission_screen.py, admission_verify.py admit4650000.jsonl, admission_resume.py and protect_high.py. For 4660100 call candidate_trace.trace((4660100,8,-75,-20,'W7',0)). Python 3.12.16, g++ 14.2.0. Keep outputs outside Git.

Use admission_resume.py directly for the extension. The original admission_high.py verifier compared tuples to lists after row 200. The corrected wrapper validates the ordered prefix and reads uniform JSON before checking. The full 256 rows were retained without duplicate inputs.

SHA256
- admit4650000.jsonl df685bf11394542763810677d9a364e787f649140aecf86ba1035cab022ea4d8
- admit4660000.jsonl 4d68f6250d4df180bd1f9e8689e8aa813f21b4aac4eb6289dcf87ddde379b9e3
- protect_high.jsonl 50a48c22c0ff6d1881ca1dfc7d8c7275f6b65921e0b42b16b15795d3012637d2
