# Motor Pod Design Rationale

Key mechanical, thermal, and DFM decisions for `Indoor_Vertical_Pod_ABS`.

---

## 1. Bolted Bottom Motor Cradle Hatch (`MotorCradle_Hatch_ABS`)
- **Problem:** An earlier unibody pod floor socket trapped the `MY1016Z` barrel ("ship-in-a-bottle" assembly), making motor installation and servicing difficult.
- **Decision:** Split the lower motor cradle into a conformal `6.0 mm` curved bottom plate seating flush into the pod's `R = 320 mm` smiling bottom arc, retained by `6 × #8-32` flush countersunk screws into brass heat-set inserts. Verified in 71k-node CalculiX FEM at `2.31 MPa` peak (`SF = 13.8×`) under worst-case `3g` carry jerk.

---

## 2. Full-Span `8.0 mm` Bulkhead & Wall/Infill Strategy
- **Decision:** Rather than globally thickening the `309 mm` ABS tub walls (which increases ABS warping and delamination risk), keep `6.0 mm` perimeter / `4.5 mm` front-rear walls and tie both handle roots, both `AlignmentPins_316SS` sockets, all `4 × 1/4"-20` motor standoffs, and the pinion dome into a single **`8.0 mm` full-span horizontal bulkhead diaphragm** (`Z = 227.5..235.5 mm`).
- **Critical Print Orientation:** Print `DrivePod_Tub_Arc_ABS` **flat on its `Y = 18 mm` back face** with `5` perimeters, `30%` gyroid infill, and a **`100%` local infill modifier** on both handle loops and front-face buttresses. Under worst-case one-handed `3g` jerk (`150 N` on a single handle), peak handle-root stress reaches `16.90 MPa` (`SF = 1.89×` XY vs. `1.07×` Z), proving continuous XY perimeter wrapping is mandatory.

---

## 3. Separate Steel `6 × 6 mm` Pinion Key & Straddle Bearing
- **Why Separate Steel Key:** `20 N·m` on a `Ø17 mm` shaft produces `2,353 N` of tangential key shear (`22–31 MPa` localized bearing/shear stress), which would shave an integral printed ABS key. Using the steel `6 × 6 mm` keystock with `R = 0.8 mm` vertical fillets in the `Pinion_11T_Spur_ABS` keyway gives `SF > 20×` on the key.
- **Upper `6004-2RS` Straddle Bearing:** Supports the top stub of the `11T` pinion inside the master dome, preventing cantilever shaft bending and gear-mesh tilt while remaining axially floating so thermal growth never binds the bearing.

---

## 4. Modular L-Shaped Electronics Cartridge & Enclosed Thermal Strategy
- **Decoupled Iteration:** Isolating the electronics onto a `~63 cm³` (~1 hr print) skeletonized L-sled allows rapid iteration of the power-latch PCB, `Vbat` divider, and wiring without reprinting the `~1,042 cm³` pod body.
- **No Active Fan:** Winding/unwinding is an intermittent `30–90 s` cycle (`~3–5 W` electronics dissipation at `15 A / 18 V`, with `MD20A` rated `20 A` continuous without a heatsink). Keeping the pod/cartridge enclosed and splash-resistant protects against pool humidity, chlorine, and wet hands. Light-colored ABS, firmware runtime/cooldown watchdogs, desiccant packs, and an optional `75–85 °C` NC thermal cutout on the `MY1016Z` barrel handle motor heat rejection (`~80–135 W` intermittent).

---

## 5. Brass Heat-Set Inserts on Recurring Service Joints
- All recurring service joints (`ElectronicsCartridge` collar `5 × #8-32`, `PinionShroud` `4 × #8-32`, `MotorCradle_Hatch` `6 × #8-32`, `ElectronicsCartridge_Door` `5 × #6-32`) use brass heat-set inserts instead of self-tapping screws into ABS.
- Stainless-into-brass eliminates thread galling, and keeping 100% of brass inserts on the dry indoor pod eliminates outdoor galvanic corrosion risk.

---

## 6. Exterior Notched Battery Shelf & Direct `10 AWG` Routing
- The `~1.1 kg` Ridgid 8.0 Ah battery is supported in direct compression by split exterior shelf pads at `Z = 113.8 mm` (holding front-wall stress to `4.12 MPa` / `SF = 7.8×` under `3g` jerk), while a `36 mm` center gap lets the stiff `10 AWG` TerraFirma leads sweep gently into the adjacent `Ø14 mm` grommet at `(X = +2.0, Z = 140.0 mm)`.
- Note: `WAGO 221-413` clamps max out at `12 AWG` — terminate the `10 AWG` battery leads directly to the `30 A` fuse holder / `MD20A` screw terminals (or use `WAGO 221-613`).
