"""Score the final RGBA8 plane of the documented, entirely synthetic HUD fixture.
RGB code values; alpha deliberately ignored. Not an FPS or full-image quality score.
No dependencies, collection hooks or network access. Raw data stays on the caller's machine.
"""
import argparse
import json
from pathlib import Path

WIDTH, HEIGHT = 512, 288
TARGET = (84, 210, 250)
INK = ((149, 182, 177, 186), (149, 186, 153, 204), (173, 186, 177, 204),
       (153, 200, 173, 204), (159, 191, 167, 195))
REGION = (132, 174, 198, 213)


def _indices(rect):
    x0, y0, x1, y1 = rect
    return (y * WIDTH + x for y in range(y0, y1) for x in range(x0, x1))


def score(rgba):
    if len(rgba) != 4 * WIDTH * HEIGHT:
        raise ValueError('expected a tightly packed 512 x 288 RGBA8 surface')
    ink = set().union(*(_indices(r) for r in INK))
    inside = sum(max(abs(rgba[4*i+c]-TARGET[c]) for c in range(3)) <= 48 for i in ink)
    ghosts = sum(i not in ink and rgba[4*i+2] >= 172 and rgba[4*i+1] >= 145 and rgba[4*i] < 145
                 for i in _indices(REGION))
    return {'ink_pixels': len(ink), 'correct_color_pixels': inside, 'halo_pixels': ghosts,
            'ink_recall': inside/len(ink), 'halo_per_expected_ink_pixel': ghosts/len(ink),
            'passes_this_hud_gate_only': inside/len(ink) >= .88 and ghosts/len(ink) <= .10}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rgba_file', type=Path)
    args = ap.parse_args()
    with args.rgba_file.open('rb') as f:
        report = score(f.read(4 * WIDTH * HEIGHT + 1))
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['passes_this_hud_gate_only'] else 1)
