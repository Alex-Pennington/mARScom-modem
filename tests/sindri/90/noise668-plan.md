# 668 · D11/12 noise endpoints

December 28 · Sindri · I21 · [Survey signal](report658.md)

Do wrong EOMs under additive noise need the wrong endpoint? Use disjoint
payload seeds 6680201 and 6680202 on D11US and D12US at stock 8441166,
on the #90 channel without phase turns. Compare 240-byte clean and noisy
inputs with the same source and add genuine 120-byte clean controls.
Use both receive paths and 900-count Gaussian noise as in the survey.
Two independent payload draws. Paths and modes within seed are dependent.

D11US holds 1920 information bits per block and D12US holds 2560. The
end marker begins at a block boundary only for D11US. Check native bit
position, overlap errors and spans, WID, checksum, extensions and exact
paired transitions. Require all clean controls exact. Keep no event and
no EOM separate. One corrupted synchronized delivery with EOM at bit
1920 rules out endpoint displacement alone. Do not infer rates, closed
loop acceptance, causal mode differences or hardware transfer.
Zero wrongs, extensions and valid losses required for any future candidate.
