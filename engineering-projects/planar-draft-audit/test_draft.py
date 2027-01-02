"""Run with Python configured for the FreeCAD and Part modules."""
import math
import runpy
import unittest
from pathlib import Path
from collections import Counter

import FreeCAD as App
import Part

macro = runpy.run_path(str(Path(__file__).with_name("PlanarDraft.FCMacro")))
audit = macro["audit"]
report = macro["report"]
V = App.Vector


def slanted_block(angle):
    # A 20 mm rise with a known horizontal offset creates two opposing slopes.
    corners = [V(0, 0, 0), V(40, 0, 0), V(40, 25, 0), V(0, 25, 0)]
    base = Part.Face(Part.makePolygon(corners + [corners[0]]))
    return base.extrude(V(20 * math.tan(math.radians(angle)), 0, 20))


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.box = Part.makeBox(40, 25, 10)

    def test_box_and_area(self):
        rows = audit(self.box)
        self.assertEqual(Counter(r[2] for r in rows), {"ZERO": 4, "MEETS": 1, "OPPOSITE": 1})
        self.assertAlmostEqual(sum(r[3] for r in rows if r[2] == "ZERO"), 1300)

    def test_half_degree_wall(self):
        rows = audit(slanted_block(0.5))
        low = [r for r in rows if r[2] == "LOW"]
        self.assertEqual(len(low), 1)
        self.assertAlmostEqual(low[0][1], 0.5)
        self.assertTrue(any(abs(r[1] + 0.5) < 1e-7 and r[2] == "OPPOSITE" for r in rows))

    def test_threshold_and_steeper_wall(self):
        for angle in (1, 2, 5):
            rows = audit(slanted_block(angle))
            self.assertTrue(any(abs(r[1] - angle) < 1e-7 and r[2] == "MEETS" for r in rows))

    def test_300_wall_angles(self):
        for step in range(1, 301):
            angle = step / 100
            expected = "LOW" if angle < 1 else "MEETS"
            rows = audit(slanted_block(angle))
            with self.subTest(degrees=angle):
                self.assertTrue(any(abs(a - angle) < 1e-7 and state == expected
                                    for _, a, state, _ in rows))

    def test_reverse_pull(self):
        shape = slanted_block(1.5)
        for a, b in zip(audit(shape), audit(shape, (0, 0, -7))):
            self.assertEqual(a[0], b[0])
            self.assertAlmostEqual(a[1], -b[1])

    def test_diagonal_axis(self):
        values = sorted(round(r[1], 6) for r in audit(self.box, (3, 0, 3)))
        self.assertEqual(values, [-45, -45, 0, 0, 45, 45])

    def test_rotation_and_translation(self):
        self.box.rotate(V(), V(0, 1, 0), 30)
        self.box.translate(V(2, 3, 4))
        angles = sorted(round(r[1], 5) for r in audit(self.box))
        self.assertEqual(angles, [-60, -30, 0, 0, 30, 60])

    def test_bore_is_skipped(self):
        cut = self.box.cut(Part.makeCylinder(3, 12, V(20, 10, -1)))
        rows = audit(cut)
        self.assertEqual(len(rows), 7)
        skipped = [r for r in rows if r[2] == "SKIPPED"]
        self.assertEqual(len(skipped), 1)
        self.assertIsNone(skipped[0][1])
        self.assertAlmostEqual(skipped[0][3], 60 * math.pi)

    def test_all_curved(self):
        self.assertEqual({r[2] for r in audit(Part.makeSphere(5))}, {"SKIPPED"})

    def test_invalid_inputs(self):
        for direction in ((0, 0, 0), (0, 1), (math.inf, 1, 0), (1, 0, math.nan)):
            with self.assertRaises(ValueError):
                audit(self.box, direction)
        for target in (-2, 0, 91, math.nan):
            with self.assertRaises(ValueError):
                audit(self.box, target=target)

    def test_rejects_invalid_geometry(self):
        other = Part.makeBox(5, 5, 5, V(80, 0, 0))
        for shape in (None, Part.Shape(), self.box.Faces[0], self.box.fuse(other)):
            with self.assertRaises(ValueError):
                audit(shape)

    def test_report_and_selection(self):
        doc = App.newDocument("DraftTest")
        self.addCleanup(App.closeDocument, doc.Name)
        obj = doc.addObject("Part::Feature", "Demo")
        obj.Shape = self.box
        doc.recompute()
        self.assertIn("ZERO 4 | LOW 0 | OPPOSITE 1 | MEETS 1 | SKIPPED 0", report([obj]))
        self.assertEqual(len(doc.Objects), 1)
        self.assertAlmostEqual(obj.Shape.Volume, 10000)
        for selection in ([], [obj, obj]):
            with self.assertRaises(ValueError):
                report(selection)

    def test_nested_feature(self):
        doc = App.newDocument("NestedDraftTest")
        self.addCleanup(App.closeDocument, doc.Name)
        child = doc.addObject("App::Part", "Group").newObject("Part::Box", "Box")
        doc.recompute()
        with self.assertRaises(ValueError):
            report([child])


if __name__ == "__main__":
    unittest.main(verbosity=2)
