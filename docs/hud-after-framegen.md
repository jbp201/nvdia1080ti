# Verified on Pascal: move screen-space HUD ink after frame interpolation

**Experimental pixel result on one physical GTX 1080 Ti; not a game-speed release.** We measured two intermediate frames in each of four separate runs, in A/B/B/A order. The same Helix 2x provider and test executable, 512×288 render/output extent, synthetic colour, depth, motion, covered geometry and final image targets were used. Only the location of the *same* fixed cyan glyph changed: A baked it into colour before interpolation; B left it out of scene colour and composited its premultiplied UI plane afterward. Reference final output is byte-identical at each of the seven real or halfway scene instants. This is a real, fenced GPU pixel readback with verified input echo, not a screenshot of the desktop.

| Routing (each repeated in reverse order) | Correct colour on glyph: first / second midpoint | Halo outside the glyph: first / second midpoint |
|---|---:|---:|
| A: HUD baked before FG | 11.41% / 35.60% | 10.87% / 9.78% |
| B: HUD composited after FG | 100% / 100% | 0% / 0% |

The measured glyphs are opaque; an additional semitransparent panel exercises the alpha compositor. The moving object's centre was at the expected spatial midpoint and its silhouette IoU was 1.0 in both arms. Post-composition agreed with the independent CPU formula to within **one 8-bit code value**. A spatial midpoint is not a clean temporal cadence; this test does not measure scanout, input lag or game FPS. It is a reason to trace whether a separate UI plane actually reaches the player compositor, not to try to extract HUD pixels by colour from a game frame. Some scene-specific elements may already be baked or may lack a separate plane.

[The dependency-free checker](../src/overlay_gate.py) evaluates the same fixed cyan mask on an explicitly supplied, tightly packed synthetic final RGBA8 image; its score is *local*, not a guarantee for the rest of the image. It includes no images, binaries, user traces or game data. Test it with `python -B -m unittest discover -s tests`. The gold/occlusion/scene tests were measured separately; the public checker intentionally does not claim to perform those checks.
