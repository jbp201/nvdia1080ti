# Milestone 0.1 — distinguish a doubled submission count from smooth 2× cadence

For every complete `previous real → generated → next real` triple, compute `(gen - previous real) / (next real - previous real)`. A regularly spaced 2× stream tends towards 0.50; a result near 0.90 means two submissions tended to reach DXGI close together. Do not treat this as a panel-photon or input-latency experiment. Windows flip queues, dropped/replaced presents and panel sync can change what appears on screen.

On one GTX 1080 Ti (11 GiB) / i3-12300T / 16 GiB host, with a community HLX 4 (4.1.2) spatial/temporal upscaler path and Helix software FG (2×), we reanalyzed independent forward/reverse runs. Each window was a predetermined 40 s of the same stationary scene. These are numerical aggregates only:

| Trace | Complete triples | Median generated phase | Fraction in 35–65% center band | Median G→next real |
|---|---:|---:|---:|---:|
| First order | 184 | 0.9019 | 4.35% | 19.06 ms |
| Reverse order | 180 | 0.9059 | 2.78% | 18.38 ms |

The samples used an internal output target of 1280×720. This does **not** establish visual correctness or performance while driving. The observations identify a bottleneck in even presentation that survives the change of test order, not a correction to game rendering. The next experiment changes only the slow-frame scheduler under the same renderer binary in both arms. The cost can be delayed presentation of the newest real frame; test base frame times, coverage, observed scene and the interval distribution **before** any play recommendation. A second interpolation chain must not be added simply to multiply counters.

## What is excluded

* A missing event ID or malformed order is not treated as a successful pair. A trace that fails to bracket the requested window does not yield a submitted rate. Reversed timestamps are never sorted to conceal bad input.
* Only complete real-to-real intervals containing exactly one generated event are scored. Passthrough and multiple-generated intervals are counted and reported separately.
* Without DXGI scanout/latency evidence, no result here is a new monitor FPS or responsiveness guarantee. No user artifacts are included.
