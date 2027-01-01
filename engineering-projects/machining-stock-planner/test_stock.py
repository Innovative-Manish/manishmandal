"""Headless regression tests using FreeCAD's solid modelling kernel."""
import math
from pathlib import Path
import random
import runpy
import unittest

import FreeCAD as App
import Part

macro = runpy.run_path(str(Path(__file__).with_name("StockPlanner.FCMacro")))
plan = macro["plan"]
report = macro["report"]


class StockTests(unittest.TestCase):
    def setUp(self):
        self.block = Part.makeBox(80, 40, 10)

    def test_default_blank_and_mass(self):
        result = plan(self.block)
        self.assertEqual(result["required"], (84, 44, 12))
        self.assertEqual(result["blank"], "S2")
        self.assertEqual(result["oriented"], (85, 45, 15))
        self.assertAlmostEqual(result["stock_g"], 154.9125)
        self.assertAlmostEqual(result["part_g"], 86.4)
        self.assertAlmostEqual(result["removed_g"], 68.5125)
        self.assertAlmostEqual(result["yield_pct"], 100 * 32000 / 57375)

    def test_through_hole(self):
        tool = Part.makeCylinder(5, 14, App.Vector(40, 20, -2))
        result = plan(self.block.cut(tool))
        self.assertEqual(result["blank"], "S2")
        self.assertAlmostEqual(result["net_mm3"], 32000 - 250 * math.pi)
        self.assertEqual(round(result["yield_pct"], 2), 54.40)

    def test_axis_lock(self):
        self.assertEqual(plan(self.block, swaps=False)["blank"], "S3")

    def test_exact_fit(self):
        result = plan(self.block, [("exact", (80, 40, 10))], (0, 0, 0))
        self.assertEqual(result["yield_pct"], 100)
        self.assertEqual(result["removed_g"], 0)

    def test_no_rounding_up(self):
        result = plan(self.block, [("short", (83.999999, 44, 12))])
        self.assertIsNone(result["blank"])

    def test_no_fit(self):
        self.assertIsNone(plan(Part.makeBox(120, 40, 10))["blank"])
        self.assertIsNone(plan(self.block, [])["blank"])

    def test_smallest_volume_and_first_tie(self):
        blanks = [("large", (100, 80, 40)), ("first", (44, 84, 12)),
                  ("second", (84, 44, 12))]
        self.assertEqual(plan(self.block, blanks)["blank"], "first")

    def test_placement(self):
        self.block.translate(App.Vector(30, 50, -2))
        self.block.rotate(App.Vector(), App.Vector(0, 0, 1), 45)
        result = plan(self.block)
        self.assertAlmostEqual(result["part"][0], 120 / math.sqrt(2))
        self.assertAlmostEqual(result["part"][1], 120 / math.sqrt(2))
        self.assertIsNone(result["blank"])

    def test_300_inventories_against_sorted_dimensions(self):
        # An independent fit check when all six axis permutations are allowed.
        rng = random.Random(5)
        for case in range(300):
            dims = [rng.randint(1, 100) for _ in range(3)]
            extra = [rng.randint(0, 4) for _ in range(3)]
            need = sorted(d + 2 * m for d, m in zip(dims, extra))
            blanks = [(str(n), [rng.randint(1, 120) for _ in range(3)])
                      for n in range(12)]
            fits = [(math.prod(b), int(n)) for n, b in blanks
                    if all(x >= y for x, y in zip(sorted(b), need))]
            chosen = plan(Part.makeBox(*dims), blanks, extra)
            expected = str(min(fits)[1]) if fits else None
            self.assertEqual(chosen["blank"], expected, msg=f"case {case}")

    def test_bad_inputs(self):
        for options in (dict(density=0), dict(density=math.nan),
                        dict(per_face=(0, -1, 1)), dict(per_face=(1, 1)),
                        dict(blanks=[("bad", (1, 0, 3))]),
                        dict(blanks=[("x", (90, 80, 60))] * 2)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                plan(self.block, **options)

    def test_invalid_shapes(self):
        other = Part.makeBox(10, 10, 10, App.Vector(120, 0, 0))
        for shape in (Part.Shape(), self.block.Faces[0], self.block.fuse(other)):
            with self.assertRaises(ValueError):
                plan(shape)

    def test_report_does_not_change_document(self):
        doc = App.newDocument("StockTest")
        self.addCleanup(App.closeDocument, doc.Name)
        obj = doc.addObject("Part::Feature", "Sample")
        obj.Shape = self.block
        doc.recompute()
        self.assertIn("Blank S2", report([obj]))
        self.assertEqual(len(doc.Objects), 1)
        self.assertAlmostEqual(obj.Shape.Volume, 32000)
        with self.assertRaises(ValueError):
            report([])
        obj.Shape = Part.makeBox(120, 40, 10)
        self.assertIn("NO FIT", report([obj]))

    def test_nested_part_rejected(self):
        doc = App.newDocument("NestedStockTest")
        self.addCleanup(App.closeDocument, doc.Name)
        group = doc.addObject("App::Part", "Container")
        child = group.newObject("Part::Box", "Child")
        doc.recompute()
        with self.assertRaises(ValueError):
            report([child])


if __name__ == "__main__":
    unittest.main(verbosity=2)
