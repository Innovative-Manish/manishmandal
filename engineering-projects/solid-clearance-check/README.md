# FreeCAD solid clearance check

Select two parts to find out whether they meet a minimum gap, touch, or occupy the same space. The macro reports millimetres and cubic millimetres without changing the document. It checks the current position only.

## Try it in FreeCAD

1. Download [Clearance.FCMacro](Clearance.FCMacro) using **Download raw file**. Keep the extension. The default gap target is **2 mm** for demonstration. Edit `MIN_GAP_MM` near the top to use a different target.
2. Create two 10 × 10 × 10 mm cubes in the Part workbench. Leave the first at the origin. Set the second cube's **Placement → Position → X** to 13 mm. Leave Y and Z at zero.
3. Open **View → Panels → Report view**. Ctrl-select the two objects in the model tree.
4. Choose **Macro → Macros**, set the user macro directory to the download folder, select the file and execute it. After moving a cube, recompute and rerun the macro.

| Second cube X | Expected status | Gap | Overlap |
| ---: | --- | ---: | ---: |
| 13 mm | PASS | 3 mm | 0 mm³ |
| 12 mm | PASS | 2 mm | 0 mm³ |
| 11 mm | BELOW TARGET | 1 mm | 0 mm³ |
| 10 mm | CONTACT | 0 mm | 0 mm³ |
| 9 mm | INTERFERENCE | 0 mm | 100 mm³ |

At 9 mm the cubes share a 1 × 10 × 10 mm slice. A distance of zero alone cannot tell this case apart from contact. The macro first intersects the solids to measure shared volume, then measures minimum distance if there is no significant overlap. CONTACT is reported separately even with a zero target.

## Run the tests

Keep [test_clearance.py](test_clearance.py) beside the macro. From this directory, run the following with a Python interpreter that can import FreeCAD and Part. The library path below is the one used on the Linux test system. Adjust it for your installation.

```sh
PYTHONPATH=/usr/lib/freecad-python3/lib /usr/bin/python3 test_clearance.py
```

All 10 tests passed with FreeCAD 1.0.0 in headless mode. Examples include complete containment, invalid inputs, object placements and a pin of radius 3.8 mm in a concentric bore of radius 4 mm. Its **radial** clearance is 0.2 mm. Desktop selection and display, other FreeCAD versions and other operating systems have not been tested.

## Scope

- Use two independent top-level Part features or bodies, each with one solid in the same document. Select whole objects. For a compound, only its single solid is measured. Nested assemblies, links and meshes are outside scope.
- The linear comparison tolerance is 0.0000001 mm. Shared volumes up to 0.000000001 mm³ are treated as numerical noise. CAD kernel tolerances may dominate for near-coincident faces. Inspect borderline results manually.
- The check does not account for motion, manufacturing variation or deformation. Set the target from your own design requirements.
