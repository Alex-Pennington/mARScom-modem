# 604ja · The wrong leaders survive every resolution of tied digits

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject changing only tie handling.** Even with separate choices
for each bit and path, the wrong word has at least 175 more votes
than truth on 40126412/8 and at least 226 more on 40126433/5.
At least one strict view comparison must change to reverse either
decision under this method.

[Plan](coherence604iz-results.md#next-check-604ja) ·
[calculation](ties604ja.py) · [checks](test_ties604ja.py).
Hold every strict [agreement](coherence604iz-results.md) choice
fixed. At a tie allow any convex combination of raw and compensated
soft values independently for both bits on each path. This includes
every common tie rule confined to the original two views.

| Seed / word | Tied digits (zero-based) | Original truth → maximum | Original wrong leader → minimum | Minimum gap |
|---|---|---:|---:|---:|
| 40126412 / 8 | 0, 3, 4, 5 | 0 → 0 | 175 → 175 | 175 |
| 40126433 / 5 | 25, 35 | 72 → 72 | 298 → 298 | 226 |

Every tied agreement was exactly one. Both bit values differed
between views on every affected digit and path. This exposes
12,288 and 6,144 soft values respectively. Equal ratios do not
mean identical observations.

Apply the [604iu extrema](reach604iu-results.md) only to exposed
coordinates. Each truth-favorable choice maximizes the gap to
every rival simultaneously. Each adverse choice for the original
wrong leader minimizes its gap to every rival. For that minimum,
only paths it originally won can be forced wins. No tied trellis
maxima occurred. Rechecked the first and last path of each extremum
on each word with a separate integer trellis and encoder.

These bounds concern two selected failures. They do not establish
the behavior of another ranking method. No new signals, changed
delivery, independent rate estimate or receiver action.

## Reproduction

Reused stored 604im, 604iq and 604iz evidence. To reconstruct the
two signals from source use the [604im setup](depth604im-results.md#reproduction)
and run from this directory.

~~~sh
python3 -B -m unittest test_ties604ja
OPENBLAS_NUM_THREADS=1 python3 -B ties604ja.py
~~~

## Next check 604jb

Sindri · P0 I01 / R03. Keep all ties free and release strict
digits by increasing absolute difference between the two exact
agreement ratios, lower digit first on equality. Locate the first
prefix where the forced wrong floor falls below the truth ceiling.
Verify both adjacent counts and record the strict digits needed.
A crossing only ends this exclusion proof. It cannot establish
a correct plurality or justify changing a receiver.
