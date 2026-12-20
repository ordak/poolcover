# System Specification — Pool Cover Motorized Reel Drive (`v6`)

**Target Reel:** VINGLI 18 ft Solar Pool Cover Reel (`Ø3"` / `76.0 mm` aluminum tube + `Ø1.5"` / `38.1 mm` plastic end-stub, `76.2 mm` long) — see [VINGLI Reference](../../../reference/system/vingli/VINGLI_G26000406_reference.md)  
**Target 3D Printer:** Anycubic Kobra S1 Max (`350 × 350 × 350 mm` build volume, `0.4 mm` nozzle)  
**Master CAD Assembly:** [pool_cover_reel_drive_v6_crown.FCStd](cad/pool_cover_reel_drive_v6_crown.FCStd)  
**Parametric Builder:** [build_v6_crown_drive.py](cad/build_v6_crown_drive.py)

---

## 1. System Architecture & Module Split

The device splits into a **permanent outdoor mechanical frame** and a **removable indoor drive pod** (with a modular slide-in electronics cartridge):

1. **Permanent Outdoor Module (`Outdoor_Frame_and_CrownGear_ASA`):**
   - Bolted year-round to the concrete pool deck (`4 × 3/8"` 316 SS concrete anchors in a symmetric `330 × 211.3 mm` footprint).
   - Built from `1" × 1" × 1/16"` (`1.59 mm` wall, `22.22 mm` ID) 6063-T5 closed 4-sided hollow square aluminum tubing (`~5.5 ft` across 7 cut pieces).
   - 5 sculpted blind-socket UV-stabilized ASA fittings with integral `21.4 × 21.4 mm` anti-crush cores plus 13 drop-in ASA anti-crush spacer blocks so **100% of hollow-tube bolt locations** have internal anti-crush support.
   - `55T` ASA crown gear (`Ø332.4 × 34 mm`), 1-solid 360° safety shroud (`Ø347.0 mm`), in-plane aluminum thrust crossbar carrying twin stacked `S608-2RS` backup rollers, machined PTFE bushing + PTFE thrust washer, and quick-release `FactoryWheelStubAdapter_ASA` for the factory 12.5" VINGLI handwheel.
   - **v6 Steel-Backed Docking Interface:** `1/8"` 316 SS latch catch L-brackets (`LatchCatchBrackets_316SS`), 0° cylindrical `3/8"` 316 SS alignment pins (`AlignmentPins_316SS`), and lower compression bumpers (`LowerPitchBumpers_ASA`).
2. **Removable Indoor Drive Pod (`Indoor_Vertical_Pod_ABS`):**
   - Stored indoors out of UV, rain, and chlorinated pool air (`~4.8–5.0 kg` loaded).
   - Detailed in [pod/spec.md](pod/spec.md) and [shared/INTERFACE.md](../../../shared/INTERFACE.md).

---

## 2. Global Coordinate System

| Axis | Origin / Convention |
|---|---|
| **`X` (Lateral)** | `X = 0` = reel shaft & pinion centerline; `-X` = motor & battery side; `+X` = electronics cartridge bay |
| **`Y` (Reel Axis)** | `-Y` = toward pool / `Ø3"` reel tube (`Y = -260..-20 mm`); `Y = 0` = portal frame centerplane; `+Y` = outboard / operator side |
| **`Z` (Vertical)** | `Z = 0` = concrete pool deck; `Z = 410.0 mm` = reel shaft centerline (matches opposite VINGLI stand) |

---

## 3. Drivetrain & Load Requirements

| Parameter | Specification |
|---|---|
| **Design Torque (Normal / Peak)** | `50 N·m` nominal / `100 N·m` peak at reel shaft |
| **Gearset** | 90° face-gear (crown gear + spur pinion), `5:1` ratio (`55T` ASA crown / `11T` ABS pinion), module `m = 5.5 mm`, `25°` pressure angle |
| **Crown Pitch Radius** | `R_m = 151.25 mm` (`R_eff = 153.0 mm`) |
| **Peak Tooth Loads (`100 N·m`)** | Tangential `F_t = 661 N` (`±X`), Axial separating thrust `F_a = 308 N` (`-Y` crown / `+Y` pinion), Resultant `F_res = 729 N` |
| **Motor** | MY1016Z `24V 250W 75 RPM` brushed gearmotor (`Ø17 mm` keyed shaft) driven at `18 V` nominal (~`56 RPM` motor → ~`11 RPM` reel) |
| **Power Source** | Ridgid 18V battery pack (up to 8.0 Ah MAX Output) via TerraFirma 6-hole adapter (`10 AWG` leads) |
| **Control PoR** | Wireless PRC-1 BLE remote + M5Atom Lite + momentary Power/BT pushbuttons & self-latching power cutoff — see [shared/INTERFACE.md](../../../shared/INTERFACE.md) |

---

## 4. Aluminum Portal Frame Cut List (`1" × 1" × 1/16"` 6063-T5 Closed Square Tube)

| Tube Piece | Qty | Cut Length | Position / Orientation |
|---|---:|---:|---|
| Rear base cross-bar (`base_cross`) | 1 | `355.4 mm` (`14.00"`) | `X = ±177.7`, `Y = 0`, `Z = 8.0..33.4 mm` |
| Front base tie-bar (`tie_f`) | 1 | `304.6 mm` (`12.00"`) | `X = ±152.3`, `Y = 114.6..140.0`, `Z = 8.0..33.4 mm` |
| Longitudinal base skids (`skid_l/r`) | 2 | `127.3 mm` (`5.01"`) | `X = ±165.0`, `Y = +12.7..+140.0`, `Z = 8.0..33.4 mm` |
| Canted trapezoidal portal legs (`leg_l/r`) | 2 | `~385 mm` (`15.16"`, `15.98°` cant) | `X = ±165.0` (`Z = 33.4`) → `X = ±60.0` (`Z = 400.0`) |
| In-plane thrust roller crossbar (`CrownThrustCrossbar_1in_Al`) | 1 | `184.1 mm` (`7.25"`) | `X = ±92.1`, `Y = -12.7..+12.7`, `Z = 228.0 mm` |

---

## 5. Outdoor Printable & Machined Part Inventory (`Outdoor_Frame_and_CrownGear_ASA`)

| Object Name | Material | Solids | Print / Fab Notes |
|---|---|---:|---|
| `CrownGear_55T_ASA` | Light UV ASA | 1 | Fits `350 mm` bed flat (`Ø332.4 mm`); 6 × `32 mm` filleted spokes; spread orthogonal `5/16"-18` hub cross-bolts |
| `CrownGearShroud_ASA` | Light UV ASA | 1 | `Ø347.0 mm`, `Y = 2.0..54.0 mm`; monolithic upper tabs, vertically slotted lower `Z = 325 mm` tabs (`±2.5 mm` thermal float), `1.625 mm` gap to pod dome |
| `TopBushingBlock_1p5in_ASA` | Light UV ASA | 1 | Blind leg sockets + integral cores + recessed `Ø54.1 mm` bushing flange & anti-rotation key pocket |
| `AnchorFeet_ASA` | Light UV ASA | 2 | Split L/R before STL export; blind sockets + integral cores + `3/8"` concrete anchor ears |
| `PortalMidClusters_ASA` | Light UV ASA | 2 | Split L/R before STL export; recessed front pockets for `LatchCatchBrackets_316SS`, dovetail rails, and crossbar sockets |
| `FrontCornerBrackets_ASA` | Light UV ASA | 2 | Split L/R before STL export; blind sockets + integral cores + `3/8"` concrete anchor ears |
| `LowerPitchBumpers_ASA` | Light UV ASA | 2 | Split L/R before STL export; leg-clamp compression bumpers at `Z = 128 mm` bearing flush at `Y = 18.0 mm` |
| `FactoryWheelStubAdapter_ASA` | Light UV ASA | 1 | `R = 6 mm` fillet, 4 × `Ø15.5 mm` flat spotfaces, `Ø24 mm` `3/8"-16` counterbore, `5/16"` clevis pin hole |
| `AlTube_AntiCrushBlocks_ASA` | ASA | 13 | Split into 13 pieces (`21.4 × 21.4 × 24 mm`, `Ø6.9 mm` bore) for all non-blind `1/16"` Al tube bolt locations |
| `CrownThrustRoller_CenterClevis_ASA` | Light UV ASA | 1 | Print on side so axial thrust does not split Z-layers; holds twin `S608-2RS` bearings |
| `TopBushing_Sleeve_1p5in` | Machined PTFE / Delrin | 1 | **Do not print in ASA**; `Y = -20..+20 mm`, recessed `Ø54.1 × 3 mm` flange + anti-rotation key + `0.8 mm` ID bell-mouth chamfers |
| `ThrustWasher_PTFE_or_ASA` | PTFE Sheet | 1 | `Ø39.1 × Ø82 × 2.0 mm` at `Y = +20..+22 mm` |

---

## 6. Installation & Poolside Operating Requirements

- **Gears:** Run `55T/11T` gears dry (or dry-film PTFE only — never wet grease near pool deck dust).
- **Thermal Expansion:** Verify the opposite factory VINGLI stand allows axial float (`~3.8 mm` thermal expansion across the 18 ft aluminum tube).
- **Deck Anchoring:** Shim the 4 concrete anchors as needed on sloped pool decks before torquing `3/8"` 316 SS anchors.
- **Assembly Order:** Install and torque the two orthogonal `5/16"-18` crown hub cross-bolts *before* bolting on `CrownGearShroud_ASA`.
- **Corrosion Control:** All permanent outdoor fasteners must be **marine `316` stainless steel** with nickel/marine anti-seize on threads; seal blind ASA tube-socket mouths with UV-resistant marine polyurethane/silicone sealant.

---

## 7. Assembly Renders

- Isometrics & full assembly: [v5_03_iso_assembled.png](cad/renders/v5_03_iso_assembled.png)
- Integral anti-crush cores & drop-in spacer blocks: [v5_04_anticrush_cores.png](cad/renders/v5_04_anticrush_cores.png)
