# 604jd · The stored choices leave a 314-path deficit

December 30 · Sindri · P0 I01 / R03 · preliminary feasibility check.

**The existing choices cannot produce a unique correct plurality**
at the 25-digit crossing on 40126412/8. Of 1,529 paths requiring a
wrong alternative, at most 1,215 fit the six-vote limit. This
bound applies only to the supplied choices. Other legal mixtures
could still change the result.

[Plan](forced604jc-results.md#next-check-604jd) ·
[implementation](assign604jd.py) · [checks](test_assign604jd.py).

## Evidence

Reserve all seven paths able to choose truth. This is safe for a
feasibility test because assigning any such path to truth only
improves its standing. For each other path, retain its original
[agreement winner](coherence604iz-results.md) and distinct verified
winners from the favorable and original-leader adverse choices
in [604ja](ties604ja-results.md) and [604jb](prefix604jb-results.md).
Use only prefixes 0, 18, 22, 24 and 25. Prefix 27 is outside the
fixed boundary. Cut 24 checks identity only.

Each retained vector must keep every fixed bit unchanged and use
one recorded endpoint per free bit on the same training path.
A separate exact suffix search verified 4,735 distinct path and
word combinations, all unique maximizers on their own vectors.
After reservation, 4,709 choices cover 594 distinct wrong words.

Give every wrong word six slots and find a maximum bipartite
matching. Verify all 1,215 assignments and capacities. Starting
from unmatched paths, trace their candidate words and all paths
using those words. The resulting 680 paths can reach only 61
words, accommodating at most 366 votes. This proves an independent
upper bound of 1,529 − 680 + 366 = 1,215. Merely having more than
[255 wrong words](forced604jc-results.md) is insufficient.

These are dependent observations from one selected failure. This
test uses the answer and cannot establish a receiver gain.

## Reproduction

Reused stored observations and winners. For a clean reconstruction
use the [604im setup](depth604im-results.md#reproduction) and SciPy
from the [604it environment](cube604it-results.md). From this directory run

~~~sh
python3 -B -m unittest test_assign604jd
OPENBLAS_NUM_THREADS=1 python3 -B assign604jd.py
~~~

## Next check 604je

Sindri · P0 I01 / R03. Keep the prefix, truth paths and capacities
fixed. Add deterministic binary choices only on paths in the
deficient set. Use independent bits within the same allowed mask,
with a fixed seed of 604 and at most 12 rounds. Stop on a complete
matching. Require independent verification of each selected path
and all word counts. An incomplete result applies only to explored
choices. No waveform generation or receiver changes.
