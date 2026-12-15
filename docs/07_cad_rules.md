# 07 — CAD rules (CadQuery)

## 1. Environment (Saud's laptop: Nobara Linux 44, Fedora-based → `dnf`, never `apt`)
- Python packages go in a project venv. CadQuery/OCP wheels often lag the newest Python, so create the venv with **Python 3.12 via `uv`**:
  `uv venv --python 3.12 && source .venv/bin/activate && uv pip install cadquery pyyaml numpy trimesh manifold3d`
  Verify with `python -c "import cadquery; print(cadquery.__version__)"` before writing any CAD.
- Viewer: `ocp_vscode` (VS Code) or CQ-editor. Renders and animation: Blender (`sudo dnf install blender`, ask Saud before any `sudo`).
- Never use or store Saud's sudo password. Ask him to run `sudo` commands himself.

## 2. Code structure
```
cad/
  params.py            # loads params/machine.yaml + media.yaml + parts.yaml; part() raises on values docs/02 doesn't give
  parts/               # PURCHASED parts, exact from docs/02 (nema17.py, mgn12h.py, mgn7h.py, gt2.py, ext2040.py ...)
  printed/             # parts we print (x_joint.py, motor_mount_a.py, toolhead_plate.py, flexure.py ...)
  assembly.py          # full machine, every part placed by named mates, pose set by (x, y, z) machine position
  export.py            # STEP/STL/GLB + drawings
```
- One function per part: `make_<part>(p) -> cq.Workplane`. Every part also has metadata: name, material, colour, mass (from volume × density), and a purchased/printed flag.
- Placement is by **named reference points** (e.g. `mgn12h.top_center`), never by raw numbers in the assembly.
- Units: mm. Origin and axes as in docs/03.
- Purchased-part models carry a `MEASURE` flag list. `export.py` prints it so open measurements stay visible.

## 3. Printed-part design rules (FDM, 0.4 nozzle)
| Rule | Value |
|---|---|
| Min wall | 2.4 (6 perimeters for stressed parts) |
| Hole for M3 clearance / M5 clearance | Ø3.4 / Ø5.5 |
| M3 heat-set insert hole | per insert spec (typ. Ø4.0–4.2, depth 5.7) |
| Bearing/boss press fit | nominal + 0.15. **Confirm with the tolerance coupon first.** |
| NEMA 17 pilot pocket | Ø22.3 |
| Hex nut trap M3 | 5.7 across flats + 0.2 |
| Overhangs | ≤ 45° or designed bridges ≤ 15 mm, no supports on precision faces |
| Load paths | Layer lines never split along the main load (orient parts so screw tension crosses layers) |
| Max part size | from machine.yaml `printing.max_part_xyz` (ask the print service, Q3) |
| Material | PETG default. Visible covers in matte black ASA/PETG. **No PLA near the motors** (creep). |

**Tolerance coupon first:** one small printed coupon with M3/M5 holes, a Ø22 boss pocket, an MGN12 20 × 20 hole pattern, an insert hole and an idler axle hole. Print it at the same service and material, measure it, then set the fit offsets in params before printing any real part.

## 4. Fastening rules
- MGN12H block: M3 screws must not engage more than **3.5 mm**. Compute every screw length in code and assert it.
- Rails on extrusion: M3 screws into M3 T-nuts (6 mm slot), every hole used, rail pushed against a printed alignment jig while tightening.
- Extrusion joints: M5 into tapped ends + corner brackets. The ring must be square within 0.3 mm across its diagonals.

## 5. Outputs (generated, never hand-edited)
```
out/step/   every part + full assembly (STEP)
out/stl/    printed parts only, already in their print orientation
out/glb/    assembly with one named node per part (for Blender)
out/drawings/<part>.pdf   front, right, top and isometric views with overall dims,
                          hole positions, bores and critical fits annotated from params
out/bom.csv              part, qty, source (purchased/printed), material, mass, MEASURE flags
```
Drawings: CadQuery SVG projections + annotation overlay generated from the same parameters (build123d drafting tools are fine if easier).

## 6. Look (premium)
Black extrusions, matte black printed parts, one accent colour on the X-joints and toolhead face (pick from renders), and a small TENTACLYR wordmark on the toolhead cover.
Put colours in a `theme` dict so a render can try 3 accents side by side.
