# 75 bps: the success gate under strong voice interference (issue 89)

Work in progress. The plan, in five lines:

1. Reproduce test T5 with `test/m75/interference_4415.py` and write down the seeds of the false good messages.
2. Record, per message, every value the receiver has, and score each candidate limit on the same decodes.
3. Choose on one set of seeds; check on other seeds, for clean, AWGN, Watterson, 75S, 75L and T5.
4. If a candidate removes the false good messages and keeps the right ones: build it, with a test that fails on the old gate.
5. If none does: say so with the table, and describe the value the modem must report so that the screen can show a weak message as weak.
