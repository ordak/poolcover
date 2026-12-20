# Motor Pod FEM Summary

Static structural FEM validation for the removable indoor drive pod (`DrivePod_Tub_Arc_ABS` + `MotorCradle_Hatch_ABS`) and `11T` ABS spur pinion (`Pinion_11T_Spur_ABS`), solved in **FreeCAD + CalculiX (`ccx`)**.

---

## 1. `Pinion_11T_Spur_ABS` (`100 N·m` Peak Reel Torque / `20 N·m` Motor Torque)
- **Mesh:** 59,025 nodes (2nd-order tets, `Max = 3.5 mm`, `Min = 1.0 mm`), ABS `E = 2,200 MPa, ν = 0.37`.
- **Load:** `729 N` compressive normal (`-652 N` tangential + `+327 N` separating) on active involute flank faces; bore & keyway side walls fixed.
- **Results:**
  - Real peak von Mises (tooth root fillet): **`19.1 MPa`** (`0.87%` equiv. strain)
  - Max displacement: **`0.168 mm`**
  - Safety factor vs. `35–45 MPa` ABS XY yield: **`1.8–2.4×` @ 100 N·m peak** / **`3.7–4.7×` @ 50 N·m normal** — **PASS**.

![11T ABS Pinion Stress Map](plots/03_pinion_11t_abs_stress.png)

---

## 2. Assembled Pod + Motor Cradle Hatch (`71,411`-Node 3D FEM)
- **Mesh:** `71,411` nodes, `46,394` `C3D8I` incompatible-mode hex elements (`E = 2,100 MPa, ν = 0.35`, `DrivePod_Tub_Arc_ABS` + `MotorCradle_Hatch_ABS` assembled with full-span `8.0 mm` bulkhead and notched battery support shelf).

### Case 1 — Peak Stall Torque (`100 N·m` Crown → `661 N` Lateral `X` + `308 N` Axial `Y`)
| Region / Metric | Result | Safety Factor (vs. ABS XY / Z) |
|---|---|---|
| **Max Deflection** (pinion dome lip) | **`0.340 mm`** | Well within tooth mesh tolerance |
| **Bulk `P99.5` von Mises** | **`2.61 MPa`** | `12.3×` XY / `6.9×` Z |
| **Peak Localized von Mises** | **`9.56 MPa`** | `3.35×` XY |
| **Full-Span `8 mm` Bulkhead** | `P99 = 2.07 MPa`, `Max = 4.34 MPa` | `> 7×` XY |

### Case 2 — Worst-Case One-Handed `3g` Carry Jerk (`150 N` Held Solely by `+X` Handle)
| Region / Metric | Result | Safety Factor / Implication |
|---|---|---|
| **Bulk `P99.5` von Mises** | **`8.21 MPa`** | `3.90×` XY / `2.19×` Z |
| **`+X` Handle Root *(Governing Load)*** | `P99 = 11.30 MPa`, **Peak `16.90 MPa`** | **`1.89×` XY / `1.07×` Z** → **Must print flat on `Y = 18 mm` back face** (`100%` local modifier on handles/buttresses). Normal 2-handed `1.2g` carry is `~3.4 MPa` (`SF > 9×`). |
| **Battery Front Wall (with support shelf)** | `P99 = 3.17 MPa`, `Max = 4.12 MPa` | `7.8×` XY |
| **Full-Span `8 mm` Bulkhead** | `P99 = 1.68 MPa`, `Max = 4.93 MPa` | `6.5×` XY |
| **Bottom Motor Cradle Hatch** | `P99 = 0.75 MPa`, `Max = 2.31 MPa` | `13.8×` XY |
