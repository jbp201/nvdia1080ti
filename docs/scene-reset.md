# Carry a real scene discontinuity without resetting every generated frame

**Experimental source branch. This is not a playback release or a measured increase in game FPS.**

A physical GTX 1080 Ti was driven offscreen in four independent processes per synthetic scene (off/on/on/off). The same Helix 2x backend, executable, depth, motion, input images and fence-checked readback were used. Both modes reset on initialization; the sole treatment was forwarding one additional history reset at the third real input. At the authored edit, the desired output is the new endpoint; on the subsequent continuous interval the desired output is a real interpolation. No display scanout, input latency, or real-game camera cut was measured.

| Synthetic case | Flag absent at edit | Flag forwarded once at edit |
|---|---|---|
| Background and object both change distinctly | A clean new endpoint; no difference across settings | Same pixels, including the following interval |
| Background remains nearly unchanged (95.83% of scene); small foreground changes identity and position | New silhouette intersection-over-union 0.1172; old location mean RGB error 38.71 code values | Silhouette IoU 1.0; old location error 0; new endpoint exactly right |

Results repeated in both orders. At the next within-scene interval both arms returned the same actual generated texture, close to the analytic midpoint; this is **not** an argument for forcing reset every frame. The test used independent generated inputs, not game recordings or assets.

## Candidate host change

The compatibility host's existing `submitted` path retains the newest submitted SR input for a pending Present. A source-level counterexample: a not-yet-consumed input carries a real reset, a newer submitted input from the same SR context does not, and only then Present consumes the newest input. Last-value-only selection can lose the discontinuity. The real GPU experiments above established the impact of the reset *at the backend*, not that the sequence occurred in any interactive game session.

[`src/scoped-unconsumed-reset.patch`](../src/scoped-unconsumed-reset.patch) preserves the newest resources and only propagates a reported discontinuity within the same nonzero, per-context **creation generation**. No flag travels between independent SR contexts, across handle reuse, or past an already consumed input. No new Present, interpolation layer, history detector, wait or GPU resource is added. The option is off by default and gated on private QA and the Helix path. It addresses submitted samples only, not an upstream producer that never signalled the transition. Nine focused Rust tests, including all permutations of three submission IDs and consumption positions, stale inputs and cross-context rejection, passed. The compatibility host built in isolation. Real title replay, visually verified transitions and latency/tail measurements are still needed before recommending any player change.

Patch applies to an instrumented local derivative of [VIctory-GTX1080Ti](https://github.com/Mikulovefirefly/VIctory-GTX1080Ti/tree/41dfb986d07f08f1e8daf89259f2183059d24fa4); credit remains with upstream contributors. The source patch is offered under **GPL-3.0-or-later** ([license text](../COPYING-GPL-3.0.txt)); this grants no rights to unrelated providers or game material. No binaries, credentials, local path manifests, original inputs, images or integration logs are included.
