<div align="center">

# 🚀 OrkForge

### OpenRocket → Fusion 360

**Turn rocket designs into editable CAD parts — ready to inspect, refine, and prepare for 3D printing.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Autodesk Fusion](https://img.shields.io/badge/Autodesk-Fusion%20360-0696D7?logo=autodesk&logoColor=white)](https://www.autodesk.com/products/fusion-360/)
[![OpenRocket](https://img.shields.io/badge/Design-OpenRocket-orange)](https://openrocket.info/)
[![License](https://img.shields.io/badge/License-Add%20your%20license-lightgrey)](#-license)

*An OpenRocket-to-CAD importer for makers, rocketry teams, and experimental designers.*

</div>

---

## ✨ What is OrkForge?

**OrkForge** converts an OpenRocket `.ork` design into a Fusion 360 model and individual STL files for supported components.

Instead of rebuilding every rocket component by hand, import your design and generate **sketch-based, editable CAD geometry** that you can inspect and refine in Fusion 360.

### 🧰 What you get

- 🧩 **Fusion 360 design** — a `.f3d` export.
- 🖨️ **Individual STL files** — one for each supported part.
- 📝 **Conversion report** — a `_report.txt` file summarizing the export.
- 📐 **Sketch-based geometry** — editable geometry, though not linked to named parameters.

---

## 📦 Installation

1. **Download and unzip** the OrkForge package.
2. Open **Autodesk Fusion 360**.
3. Navigate to **Utilities → Add-Ins → Scripts and Add-Ins**.
4. Click the **`+`** button and select the `OpenRocketImporter` folder.
5. Select the add-in and click **Run**.
6. In the Add-Ins panel, click **Convert ORK file**.
7. Choose the `.ork` file you want to convert.

> 💡 **Tip:** Keep a copy of your original `.ork` file. Review the generated geometry before editing, exporting, or printing.

---

## 🛠️ Supported components

| Component | Support |
|---|---|
| 🔺 Nose cones | ✅ |
| 🧱 Body tubes | ✅ |
| 🔻 Transitions | ✅ |
| 🪚 Shoulders | ✅ |
| 🧪 Inner tubes | ✅ |
| 🔩 Couplers | ✅ |
| 🎯 Centering rings | ✅ |
| 🧱 Bulkheads | ✅ |
| 🚀 Engine blocks | ✅ |
| 📍 Launch lugs | ✅ |
| 🪽 Trapezoidal fins | ✅ |
| 🪽 Elliptical fins | ✅ |
| 🪽 Freeform fins with tabs | ✅ |

Support refers to the geometry described by the importer; always inspect the resulting model for your particular design.

---

## 📂 Export output

OrkForge writes the generated files to a `fusion_export/` directory next to your selected design file.

```text
your-project/
├── your-rocket.ork
└── fusion_export/
    ├── your-rocket.f3d
    ├── nose_cone.stl
    ├── body_tube.stl
    ├── fin_*.stl
    └── your-rocket_report.txt
```

*Illustrative layout — actual filenames and the number of STL files depend on the imported design.*

---

## ⚠️ Current limitations

OrkForge does not currently support:

- 🚫 Fin slots or fin cant
- 🚫 Motor clusters
- 🚫 Rail buttons
- 🚫 Tube fins
- 🚫 Pods or boosters mounted beside the core body
- 🚫 Motors, recovery gear, or mass objects as exported parts

Additional notes:

- 🔧 **Clipped transitions** are approximate.
- 🧩 A small internal lip may be added to help fuse shoulders.
- 📏 Dimensions are nominal; **print clearances are not added automatically**.
- 🧭 Check STL units and orientation in your slicer.
- 🧱 Geometry is sketch-based and editable, but is **not linked to named parameters**.

---

## 🧪 Run the parser tests

The parser tests can run without Fusion 360:

```bash
python3 tests/test_ork.py
```

These tests cover the parser only; they do not verify Fusion 360 geometry generation or printability.

---

## 🔍 Before you print or fly

Treat exported models as a **starting point, not a flight-ready certification**.

- [ ] Compare overall rocket length with OpenRocket.
- [ ] Compare body, tube, and transition diameters.
- [ ] Inspect fin profiles, tabs, shoulders, and component alignment.
- [ ] Check wall thickness, fit, and structural strength.
- [ ] Confirm STL units, scale, and orientation in your slicer.
- [ ] Validate materials, motor mounting, stability, and recovery systems independently.
- [ ] Conduct appropriate ground checks and follow your local rocketry rules before flight.

**Important:** OrkForge does not validate structural integrity, flight stability, motor compatibility, or airworthiness. A successful conversion does not guarantee that a part is safe to print or fly.

---

## 🤝 Contributing

Contributions, bug reports, and ideas are welcome!

1. Fork the repository.
2. Create a branch for your change.
3. Add or update parser tests where appropriate.
4. Open a pull request with a clear description of the change and any relevant test results.

When reporting an issue, include a minimal `.ork` example where possible, the generated report, and a description of the unexpected geometry. Remove any private or sensitive information first.

---

## 📜 License

MIT License

Copyright (c) 2026 Tarun

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


---

<div align="center">

### 🌌 Design in OpenRocket. Forge in Fusion.

**OrkForge** — from rocket concept to editable CAD.

</div>
