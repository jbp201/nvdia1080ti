import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import overlay_gate as g


def paint(rects):
    buf = bytearray(bytes((30, 50, 60, 255)) * (g.WIDTH * g.HEIGHT))
    for r in rects:
        for p in g._indices(r):
            buf[4*p:4*p+4] = bytes((*g.TARGET, 255))
    return buf


class GateTests(unittest.TestCase):
    def test_correct_fixed_ink(self):
        s = g.score(paint(g.INK))
        self.assertEqual(s['ink_recall'], 1.0)
        self.assertEqual(s['halo_pixels'], 0)
        self.assertTrue(s['passes_this_hud_gate_only'])

    def test_endpoint_shift_is_not_acceptable_ink(self):
        s = g.score(paint([(a+9,b,c+9,d) for a,b,c,d in g.INK]))
        self.assertLess(s['ink_recall'], .88)
        self.assertGreater(s['halo_pixels'], 0)
        self.assertFalse(s['passes_this_hud_gate_only'])

    def test_making_everything_cyan_is_not_a_pass(self):
        s = g.score(paint([g.REGION]))
        self.assertEqual(s['ink_recall'], 1.0)
        self.assertFalse(s['passes_this_hud_gate_only'])

    def test_zero_length_wrong_format_rejected(self):
        with self.assertRaises(ValueError): g.score(bytes(10))

    def test_scene_outside_roi_cannot_rescue_empty_hud(self):
        s = g.score(paint([(0,0,100,100)]))
        self.assertEqual(s['ink_recall'], 0)
        self.assertFalse(s['passes_this_hud_gate_only'])
