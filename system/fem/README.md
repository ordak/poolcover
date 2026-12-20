# System-Level FEM Summary & Slicing Workflow

Static structural FEM simulations were run in **FreeCAD + Gmsh + CalculiX (`ccx`)** at **100 N·m peak reel torque** (2× the `~50 N·m` nominal winding torque).

---

## 1. Load Case (`100 N·m` Peak Reel Torque)
- **Gearset:** `55T / 11T` (`5:1`), module `m = 5.5 mm`, pressure angle `α = 25°`, mean crown pitch radius `R_m = 151.25 mm` (`R_eff = 153.0 mm`).
- **Tangential mesh force:** `F_t = 661 N` (`±X`)
- **Axial separating thrust:** `F_a = F_t tan(25°) = 308 N` (`-Y` on crown gear, `+Y` on pinion)
- **Resultant tooth normal force:** `F_res = 729 N`
- **Motor shaft torque:** `T_motor = 20 N·m` (about `Z`)

---

## 2. Drivetrain FEM Summary (`100 N·m` Peak / `50 N·m` Normal)

| Component & Case | Nodes | Real Peak von Mises | Equiv. Strain | Max Displacement | Axial Sep (`-dY`) | Yield Limit | SF @ 100 N·m | SF @ 50 N·m | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`MY1016Z_SteelShaft`** *(cantilever)* | 10,503 | **117.4 MPa** *(keyway corner; 75–80 root)* | 0.056% | **0.034 mm** | — | 350–450 MPa | **3.0–3.8×** | **6.0–7.6×** | **PASS** |
| **`Pinion_11T_Spur_ABS`** *(see [pod/fem](../../pod/fem/README.md))* | 59,025 | **19.1 MPa** *(tooth root fillet)* | 0.87% | **0.168 mm** | — | 35–45 MPa (XY) | **1.8–2.4×** | **3.7–4.7×** | **PASS** |
| **`CrownGear` A:** 24 mm spokes, unsupported | 111,008 | **39.3 MPa** *(P99.9 = 26.1)* | 1.87% | **7.44 mm** | **−7.20 mm** | ~40 MPa (XY) | **1.0×** | 2.0× | **FAIL (skips)** |
| **`CrownGear` B:** 24 mm spokes + rear roller | 109,862 | **33.3 MPa** *(P99.9 = 14.0)* | 1.59% | **1.40 mm** | **−0.077 mm** | ~40 MPa (XY) | **1.2×** | 2.4× | **MARGINAL** |
| **`CrownGear` C:** **32 mm filleted spokes + rear roller** | 116,942 | **17.7 MPa** *(P99.9 = 10.7)* | 0.84% | **0.655 mm** | **−0.074 mm** | ~40 MPa (XY) | **2.3×** | **4.5×** | **PASS** |

---

## 3. Annotated Stress & Deflection Plots

- **Crown Gear Evolution (A → B → C):** ![Crown Gear Stress Comparison](plots/01_crown_gear_stress_comparison.png)
- **Axial Separating Deflection (`-7.20 mm` → `-0.074 mm`, 97× stiffer):** ![Crown Gear Axial Deflection](plots/02_crown_gear_axial_deflection.png)
- **MY1016Z Steel Shaft & Full Drivetrain Safety Factors:** ![Motor Shaft and Safety Factors](plots/04_motor_shaft_and_safety_factors.png)

---

## 4. Reproducible FEM & Structural Slicing Notes (`AnycubicSlicerNext`)

- **FreeCAD FEM Tips:**
  - Always run FEM in a separate document from the master `.FCStd`.
  - Use `SecondOrderLinear = True` and `OptimizeStd = True` on Gmsh meshes to avoid negative Jacobians on gear fillets.
  - Apply `ConstraintForce` to tooth flank **edges** (not BSpline loft faces) with explicit `App.Units.Quantity("729 N")` strings, and evaluate spatial hotspots / `P99`–`P99.9` percentiles to filter edge-load singularities.
- **Crown Gear Structural ASA Slicing Profile (Anycubic Kobra S1 Max, `0.4 mm` nozzle):**
  - `wall_loops = 7` (`~3.15 mm` shell — solid teeth, spoke fillets, and hub bore walls)
  - `top_shell_layers = 7`, `bottom_shell_layers = 7` (`1.4 mm` skins)
  - `sparse_infill_density = 40%`, `sparse_infill_pattern = gyroid`
  - `brim_type = outer_only`, `brim_width = 5 mm`, `enable_prime_tower = 0`
  - Optional local hub modifier: `Ø96 × 34 mm` cylinder at `80–100%` infill around the `5/16"-18` cross-bolt bores.
