# FreeCAD machining stock planner

Choose the smallest **by volume** rectangular blank from a list of stock on hand. The macro measures one solid, adds machining allowance on both faces of each axis and reports the orientation, mass and material yield. It reads the selection without adding or changing geometry.

## Run the example

1. Download [StockPlanner.FCMacro](StockPlanner.FCMacro) as a raw file. Keep its extension.
2. Create a Part box in FreeCAD with length 80 mm, width 40 mm and height 10 mm. Select that one object in the tree.
3. Open **View → Panels → Report view**. Under **Macro → Macros**, choose the folder containing the file, select the macro and click **Execute**.

For the sample inputs, each X and Y face needs 2 mm of extra stock. Each Z face needs 1 mm. The required size is **84 × 44 × 12 mm**.

| Inventory ID | Supplied dimensions (mm) | Result |
| --- | --- | --- |
| S1 | 80 × 40 × 12 | Too small along X and Y |
| S2 | 45 × 85 × 15 | **Selected** with 85 along X and 45 along Y |
| S3 | 90 × 50 × 20 | Fits but uses more stock |

Expected output for the uncut box at the example density of 2.70 g/cm³

```text
Box | part XYZ 80 × 40 × 10 mm
Required XYZ 84 × 44 × 12 mm
Blank S2 | align to XYZ 85 × 45 × 15 mm
Stock 154.91 g | part 86.40 g | removed 68.51 g | yield 55.77%
```

**Try a change.** Cut a centred Ø10 mm hole through the 10 mm thickness. Select the resulting cut and rerun. S2 still fits, but the part now weighs 84.28 g and yield drops to 54.40%. Changing the original box length to 120 mm gives **NO FIT** with this inventory.

## Configure your own stock

Edit the four inputs at the top of the file and save before running.

- **BLANKS** lists unique IDs and usable edge lengths in mm. Enter stock of one material after allowing for any saw losses or dimensional variation.
- **PER_FACE_MM** gives three non-negative values in part X, Y and Z order. Each is applied twice.
- **ALLOW_AXIS_SWAPS** tries all six edge assignments when true. Set it to `False` to preserve the listed axis order for grain or process constraints. With swaps disabled, the example selects S3.
- **DENSITY_G_CM3** applies to both blank and finished part. Replace the example with your material density.

Mass in grams equals volume in mm³ times density in g/cm³ divided by 1,000. Yield is 100 times solid volume divided by blank volume. Removed mass includes all material absent from the final part. Equal-volume ties favour the first fitting entry.

## Verification and limits

Run [test_stock.py](test_stock.py) beside the macro with a FreeCAD-compatible Python interpreter. On the Linux test system the command was

```sh
PYTHONPATH=/usr/lib/freecad-python3/lib /usr/bin/python3 test_stock.py
```

All 13 headless tests passed with FreeCAD 1.0.0 and Python 3.13.5. One test compares the result against an independent sorted-dimension check for 300 reproducible inventories. An offscreen selection check also captured the sample report. Interactive desktop rendering, other platforms and other FreeCAD versions remain untested.

Use one top-level solid in its current orientation. The macro uses a bounding box aligned with the document axes. It can swap blank axes but does not search arbitrary rotations. It rejects nested parts and multi-solid selections. Fit comparisons use unrounded dimensions, so review borderline fits for CAD precision and real stock variation. The tool does not check workholding, cutter access, cost or production feasibility.
