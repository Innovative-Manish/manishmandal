"""Run with a Python interpreter that can import FreeCAD and Part."""
import runpy
import unittest
from pathlib import Path

import FreeCAD as App
import Part

macro = runpy.run_path(str(Path(__file__).with_name("Clearance.FCMacro")))
check = macro["check_pair"]
report = macro["report"]


def box(x):
    return Part.makeBox(10, 10, 10, App.Vector(x, 0, 0))


class ClearanceTests(unittest.TestCase):
    def test_exact_target(self):
        self.assertEqual(check(box(0), box(12)), ("PASS", 2, 0))

    def test_shortfall(self):
        self.assertEqual(check(box(0), box(11)), ("BELOW TARGET", 1, 0))

    def test_contact_even_at_zero_target(self):
        self.assertEqual(check(box(0), box(10), 0), ("CONTACT", 0, 0))

    def test_interference(self):
        status, gap, volume = check(box(0), box(9))
        self.assertEqual((status, gap), ("INTERFERENCE", 0))
        self.assertAlmostEqual(volume, 100)

    def test_containment(self):
        inside = Part.makeBox(2, 2, 2, App.Vector(3, 3, 3))
        status, _, volume = check(box(0), inside)
        self.assertEqual(status, "INTERFERENCE")
        self.assertAlmostEqual(volume, 8)

    def test_pin_in_bore(self):
        sleeve = Part.makeCylinder(6, 10).cut(Part.makeCylinder(4, 10))
        pin = Part.makeCylinder(3.8, 10)
        status, gap, _ = check(sleeve, pin, 0.2)
        self.assertEqual(status, "PASS")
        self.assertAlmostEqual(gap, 0.2)

    def test_invalid_targets(self):
        for value in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                check(box(0), box(12), value)

    def test_invalid_shapes(self):
        for shape in (Part.Shape(), box(0).Faces[0], box(0).fuse(box(15))):
            with self.assertRaises(ValueError):
                check(shape, box(30))

    def test_document_and_selection(self):
        doc = App.newDocument("ClearanceTest")
        self.addCleanup(App.closeDocument, doc.Name)
        a = doc.addObject("Part::Box", "Left")
        b = doc.addObject("Part::Box", "Right")
        b.Placement = App.Placement(App.Vector(13, 0, 0), App.Rotation())
        doc.recompute()
        self.assertIn("PASS | gap 3 mm", report([a, b]))
        self.assertEqual(len(doc.Objects), 2)
        for selection in ([], [a], [a, a]):
            with self.assertRaises(ValueError):
                report(selection)

    def test_nested_part_rejected(self):
        doc = App.newDocument("NestedTest")
        self.addCleanup(App.closeDocument, doc.Name)
        parent = doc.addObject("App::Part", "Group")
        child = parent.newObject("Part::Box", "Inside")
        outside = doc.addObject("Part::Box", "Outside")
        doc.recompute()
        with self.assertRaises(ValueError):
            report([child, outside])


if __name__ == "__main__":
    unittest.main(verbosity=2)
