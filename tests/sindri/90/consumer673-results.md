# 673 · A valid transfer can contain an incomplete 1200S message

December 28 · I16 · Sindri · Preliminary · [Offline check](consumer673.py)

**Reject packet length, ID, order and packet CRC as independent evidence
of transmitter length.** The pinned receiver generates all four locally.
On [662](prefix662-results.md)'s four fixed-gain cut pairs, the same
360 bytes are the full short payload and only half the long one. Given
the same starting counter and four 90-byte chunks ending in LAST,
the reconstructed transfers are byte-identical to the intact short transfer.
Requiring valid packet framing would leave all four long prefixes eligible.
Refusing every such transfer would also refuse both intact short controls.
Two seeds and two related cuts each. No prevalence estimate.

## What reaches the consumer

- [Station](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L436-L446)
  increments a local counter and reports rate and blocking factor.
  [Chunk order and length](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L851-L884)
  describe available receiver bytes.
- [Packet builder](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/appa_proto.h#L78-L101)
  protects the transfer. The [local verdict](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/m110_lan/main.cpp#L589-L619)
  has no independently supplied expected payload size.
- [110A feed](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/tools/live_110a.py#L1077-L1152)
  uses LAST for completion. It submits the content check afterwards.

The fixture regenerates the two public prefixes and their suffixes from
the [seed generator](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/97a451319bb40a925ad4dc2de48d8369919ccb71/workloads/marscom-modem/sindri-completion-arm64/common.py#L28-L35)
and 662. It checks the saved exactness and PCM identity first. The pinned
C++ builder made 456 bytes per short or cut transfer and 912 per intact
long. The Python parser consumed 17-byte fragments. On both seeds the same
one-bit change passed before packetization and caused a drop afterwards.
Known true length would separate four long cuts from four full-content
short cuts but misses both same-length substitutions. This is a scoring
oracle. No independent length was found in the audited 110A feed.

These are constructed DATA transfers, not captured LAN sessions. No claim
about actual counter values, timelines, other consumers or higher-layer
framing. Keep I15 false markers separate. Preserve the payload and record
uncertainty. Next check whether a successful post-feed symbol comparison
can coexist with a missing tail. Require zero false completions and no
valid losses. No behavior change.

## Reproduce

Use the [662 fixed output](prefix662-results.md#reproduce) and fetched
8441166 pin. Linux x86_64, GCC 14.2 and Python 3.12.16. No socket or worker.

```sh
python3 -B tests/sindri/90/consumer673.py "$d/fixed"
```

Expect both seeds to pass byte-for-byte, including the damaged-packet control.
