# 804 · No tested traceback horizon restores the three fresh wrongs

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/394ca9825fb4026bf61181f351739230f8036748/SINDRI_STATUS.md)

**Reject timing alone on these [803](fresh803-results.md) inputs.**
Even choosing a path separately for each bit leaves 21 errors across
three records. These bits are wrong in every available choice below.

| Noise seed | Best single / rolling errors | Always wrong | Cheapest closed excursion vs truth | Inclusive span |
|---|---:|---:|---:|---|
| 8030101 | 13 / 13 | 7 | −46 | 688–715 |
| 8030102 | 0 / 0 | 0 | +111 | 712–719 |
| 8030103 | 21 / 21 | 8 | −118 | 661–703 |
| 8030104 | 6 / 6 | 6 | −204 | 665–674 |

[Checker](horizons804.py) takes each winning path at input indices
719–809 inclusive and each rolling traceback depth 35–91 inclusive
over bits 624–719. All 91 single paths on every case agree with the
previous releases. Rolling trials keep prior bytes fixed. Even omitting
the exit and marker restrictions, no exact choice exists for any fresh
wrong. This is a lower bound on errors within the enumerated choices.
A competing excursion is measured in [684](rival684-results.md) units
on bits 630–719. It may cover only part of a wrong record.

All four clean twins remained exact for every option. The exact noisy
8030102 lost exactness on four of 91 single horizons and no rolling
depth. The five selected [802](survivor802-results.md) cases admitted
85 common exact single horizons and 44 common rolling depths. Selection
on those cases would have overstated performance. No delivery change.

Run `python3 -B "$p/horizons804.py" "$d/802" "$d/803"` after
[803](fresh803-results.md). Expect the exact table, with tuples giving
number tested, minimum errors and number exact, followed by the
unanimously wrong indices and the minimum excursion cost and bounds.
