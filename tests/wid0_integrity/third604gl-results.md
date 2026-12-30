# 604gl · No third symbol can complete the proposed local correction

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](force604gk-results.md#next-check-604gl) · [Enumeration](third604gl.py)
· [Checks](test_third604gl.py) · [Wire order](../../third_party/m110-modem/src/m110d/appd_walsh.h)

**On 4801966 every set of three symbols containing 17 and 33
has a legal wrong competitor with identical labels at those
three positions and a strictly better bit score elsewhere.**
Changing the scores at those three positions alone cannot make
the transmitted word win under these fixed observations. On
4808102, where 17 alone was already sufficient, the same check
returns truth for all choices. No decoder action or new delivery.

## Third position chosen from the other 38

| Input | Frame | Exact choices | Distinct winners | Smallest wrong lead |
|---|---|---:|---:|---:|
| 4801966 | Native | 0/38 | 11 | 56.766629 |
| 4801966 | Flat | 0/38 | 11 | 50.414504 |
| 4808102 | Native | 38/38 | 1 | — |
| 4808102 | Flat | 38/38 | 1 | — |

The full wrong words agree between frames on 31 of 38 choices.
In each frame 19 of the 38 choices leave a 27-bit error. The
least damaged winner still has 13 errors. All 38 exact control
words agree between frames.

The same rival can prove failure for several third positions.
Among the 11 observed winners in each frame six suffice and no
five cover all choices. In the program's sorted order the six
native witnesses account for 23, 6, 3, 3, 2 and 1 previously
uncovered choices. Flat counts are 20, 8, 2, 3, 3 and 2. The
program prints the exact index subsets. Other legal paths were
not searched for a smaller proof. Choices share one received
word per case. The counts do not measure failure probabilities.

## Independent score check

Start the cyclic encoder from the first six wire bits, consume
the other 34, then the first six. Compute both parity bits by
explicit shift register, apply increment 11 and check every
label. The score in trellis order agrees with the original
symbol-order gap to 1e−8 on every selected path. Require
strictly negative truth gaps for all wrong winners. Verify
all three forced labels by re-encoding. These are independent
score calculations on the same data.

Use [604fy setup](frames604fy-results.md#reproduction) and
optional export checks. Only two saved records entered the
analysis. Require exact counts and margins to 0.001. All 12
targeted checks passed.

~~~sh
python3 -B -m unittest test_third604gl test_force604gk test_offsets604gj test_geometry604gi
python3 -B third604gl.py
~~~

## Next check 604gm

Sindri · P0 I01 / R03. Remove the requirement to include 17
and 33. Test all single positions, pairs and, if needed, triples
for the minimum feasible correction size on 4801966. Count
choices that work in both frames, with the same positive control
4808102. A strictly better legal witness excludes every subset
of positions where it agrees with truth. Independently recheck
that coverage and solve every remaining choice. Stop at the
first common feasible size or three positions. This is an
oracle limit under unchanged scores outside the chosen set.
