# Manish Mandal - Engineering & Open-Source Projects

Welcome to my open-source engineering and development workspace.

This repository is focused on building and sharing practical tools, experiments,
and resources that can help engineers and developers solve real-world problems.

## FreeCAD macros for mechanical design and sheet metal

[Generate a four-hole mounting plate](engineering-projects/freecad/Plate.FCMacro) or [calculate bend allowance](engineering-projects/freecad/BendAllowance.FCMacro) with Python. Both macros run independently.

![Top view of a 100 by 60 mm mounting plate with four 6 mm through holes](engineering-projects/freecad/plate-preview.svg)

### Run a macro

1. Open a macro above, review the code and use **Download raw file**. Keep the `.FCMacro` extension.
2. In FreeCAD, open **Macro → Macros**, set the user macro directory to the folder containing the file, select it and click **Execute**.
3. For the plate, look for a new document. For bend allowance, open **View → Panels → Report view** to read the result.

### Try the examples

| Tool | Inputs to edit in the file | Expected result |
| --- | --- | --- |
| Mounting plate | Set `length, width, thickness` and `edge, radius` in mm. Try changing length from 100 to 120. | The hole spacing along the length increases from 80 to 100 mm. The centres stay 10 mm from the edges. |
| Bend allowance | `allowance(2.0, 2.0, 90, 0.40)` uses thickness and inside radius in mm, rotation from flat in degrees and K-factor. | **4.398 mm** of neutral-axis arc length for one bend. |

Bend allowance = angle in radians × (inside radius + K × thickness). Use a K-factor calibrated for your material and tooling before production.

**Compatibility:** Default examples checked with FreeCAD 1.0.0 in headless mode. The plate produced one valid solid with four cylindrical holes. The desktop interface and later versions remain unverified.

[Report a problem or share a test result](https://github.com/Innovative-Manish/manishmandal/issues). Include the macro name, FreeCAD version, operating system, inputs and actual result. Use non-confidential examples.

## 🚀 Project Goals

The goal of this project is to create accessible, reusable, and well-documented
engineering tools while learning from and contributing to the open-source community.

Areas of interest include:

- Engineering calculations
- Mechanical design tools
- GD&T and tolerance analysis
- Engineering automation
- Technical documentation
- Web-based engineering utilities
- AI-assisted engineering workflows

## 🛠️ Current Development

The project is currently under active development.

Planned improvements include:

- [ ] Improve the website interface
- [ ] Add interactive engineering tools
- [ ] Add engineering calculation examples
- [ ] Add automated testing
- [ ] Improve documentation
- [ ] Add installation and usage examples
- [ ] Create contribution guidelines
- [ ] Add GitHub Issues for planned features

## 💡 Planned Engineering Tools

Some tools being considered for development include:

### Tolerance Stack Calculator
A web-based utility for performing dimensional tolerance-stack analysis.

Potential capabilities:
- Worst-case tolerance analysis
- RSS statistical analysis
- Bilateral and unilateral tolerances
- 1D tolerance stacks

### GD&T Utilities
Simple tools and reference implementations for common GD&T calculations.

Potential capabilities:
- MMC bonus tolerance
- Virtual condition
- Positional tolerance calculations
- Fit and clearance calculations

### Engineering Unit Converter
Conversion tools for commonly used mechanical-engineering units.

## 🤝 Contributing

Contributions are welcome.

You can contribute by:

1. Forking the repository.
2. Creating a feature branch.
3. Making your changes.
4. Adding or updating documentation.
5. Opening a pull request.

Bug reports, feature suggestions, documentation improvements, and engineering
calculation examples are also welcome through GitHub Issues.

## 📋 How to Contribute

```bash
git clone https://github.com/Innovative-Manish/manishmandal.git
cd manishmandal
```
