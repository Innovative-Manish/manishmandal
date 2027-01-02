# FreeCAD planar draft audit

Which flat walls need more draft for a chosen mould opening direction? Select one solid to get a read-only report with face IDs, signed angles, areas and a list of faces the macro could not evaluate. Use it for an initial review of moulded parts.

## Try a 40 × 25 × 10 mm box

1. Download [PlanarDraft.FCMacro](PlanarDraft.FCMacro) using **Download raw file**. Keep the extension.
2. Create a Part box in FreeCAD. Set length to 40 mm, width to 25 mm and height to 10 mm. Leave the box aligned with the document axes.
3. Select the box in the model tree. Open **View → Panels → Report view**.
4. Under **Macro → Macros**, choose the directory containing the file, select the macro and click **Execute**.

With the default +Z pull and a 1° example minimum, the summary should read

```text
ZERO 4 | LOW 0 | OPPOSITE 1 | MEETS 1 | SKIPPED 0
```

The four vertical walls have zero draft and total 1,300 mm². The top face measures +90° and the bottom measures −90°. Reverse the pull to swap their signs. A through-hole with a cylindrical wall adds a skipped face.

## Read the result

Edit `PULL` and `MIN_DRAFT_DEG` near the top of the macro to suit the tool design. Use the direction in which **one mould half moves away from the stationary part**, expressed in document XYZ coordinates. Use your own process and surface finish requirements for the minimum. The default 1° is an example.

| Category | Meaning | Suggested check |
| --- | --- | --- |
| ZERO | Face parallel to pull | Review sliding contact along this wall. |
| LOW | Positive angle below target | Review taper if the face belongs to this mould half. |
| OPPOSITE | Normal points against the chosen direction | Check the parting line and which half forms this face. |
| MEETS | Positive angle at or above target | The local angular criterion is met, including end faces. |
| SKIPPED | Surface is not represented as a plane | Inspect separately, including cylinders, fillets and spline surfaces. |

The signed angle in degrees is the arcsine of the dot product between the outward unit normal and the unit pull vector. The comparison tolerance is 0.0000001°. Face numbers refer to the current shape and can change after edits.

**Example.** A wall that shifts horizontally by 0.17454 mm over a 20 mm rise has about 0.5° of draft in magnitude. With a positive sign and a 1° target it reads LOW. The sign reverses when the pull reverses.

## Reproduce the tests

Place [test_draft.py](test_draft.py) beside the macro. Run it with a Python interpreter that can import FreeCAD and Part. On the Linux test machine the command was

```sh
PYTHONPATH=/usr/lib/freecad-python3/lib /usr/bin/python3 test_draft.py
```

The 13 tests include a sweep of 300 wall angles from 0.01° to 3.00°, a reversed pull, a rotated part, a bore, invalid inputs and selection checks. Tested with FreeCAD 1.0.0 in headless mode. A separate offscreen check captured the expected box report from the selection handler. Interactive display, other operating systems and other FreeCAD versions remain unverified.

## Limits

Use one top-level Part feature or body with a single closed solid. Nested assemblies, links, meshes and multi-solid objects are outside scope. This is a local angle check. It cannot establish tool access, assign mould halves, detect all undercuts or simulate ejection. In particular, OPPOSITE alone does not establish an undercut. Review tooling access and skipped surfaces before making design decisions.
