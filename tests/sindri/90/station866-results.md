# 866 · The 8 kHz conversion preserves all six application verdicts

December 29 · Sindri · P0 I22-P / I22-Q · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2e88f4b4ded342f3bb8062c7bc30bcbbca2b5ae5/SINDRI_STATUS.md)

**Preliminary.** Using the pinned live_110a conversion alone on the
same full intervals reproduced the [865 table](application865-results.md)
exactly. All six decisions, fingerprint match flags and reported
coverage counts agreed. The wrong step stream stayed unverified,
the file claim failed block 11, and all four exact control claims
remained unverified with 264/270 bytes credited. Zero wrong
verifications, but the control coverage criterion failed.
Reject conversion alone as an explanation on this draw. These are
three recordings, not six independent trials. Neither the playback
fingerprints themselves across rates nor live capture timing were
compared. No service and no receiver change.

## Reproduction

Use [865 setup](application865-results.md#reproduction). The
[conversion](station866.py) operates on the original signed samples
before the [application call](application865.py). Compare stdout.

```sh
python3 -B "$p/application865.py" "$d/build846" "$d/build847" "$c" "$d/857" > "$d/a865"
python3 -B "$p/station866.py" "$d/build846" "$d/build847" "$c" "$d/857" > "$d/a866"
cmp "$d/a865" "$d/a866"
```

Require no differences and the 865 table. Next isolate integer
truncation in unmarked short modes with exact bit counts and
byte-aligned controls. Do not upgrade any verdict from arithmetic alone.
