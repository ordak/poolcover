# System Design Rationale & Architecture Trade-Offs

This document captures the key mechanical trade-offs and FEM-driven design decisions for the `v6` Pool Cover Motorized Reel Drive.

---

## 1. Outdoor/Indoor Two-Module Split
- **Problem:** Poolside environments combine high UV, rain, splash, and chlorinated air—which rapidly degrade electronics, brushed motors, batteries, and standard fasteners.
- **Decision:** Keep only passive, UV-stabilized ASA + 6063-T5 aluminum + `316` stainless steel + PTFE permanently on the deck (`Outdoor_Frame_and_CrownGear_ASA`). Store the motor, Ridgid 18V battery, electronics, and ABS housing indoors (`Indoor_Vertical_Pod_ABS`) and dock it horizontally in seconds when winding/unwinding.

---

## 2. 90° Face-Gear (Crown Gear + Spur Pinion) & Rear Backup Thrust Roller
- **Why Crown Gear (`55T` ASA / `11T` ABS, `5:1`, `m = 5.5 mm`, `25°` PA):**
  - Keeps the `MY1016Z` motor vertical inside a compact hanging pod directly below the reel shaft, staying inside the `350 × 350 mm` Anycubic Kobra S1 Max bed (`Ø332.4 mm` gear, `Ø347.0 mm` shroud).
- **Critical FEM Finding — Rear Thrust Roller:**
  - At `100 N·m` peak torque, `25°` pressure angle generates `F_t = 661 N` tangential force and **`F_a = 308 N` axial separating thrust** at `R = 153 mm` (`47.1 N·m` out-of-plane disk bending moment).
  - Because printed ASA has `E ≈ 2.1 GPa`, an unsupported crown rim deflected **`-7.20 mm`** axially away from the pinion (exceeding the `5.5 mm` addendum → guaranteed tooth skipping) and drove `39.3 MPa` into sharp `24 mm` spoke roots (`SF ≈ 1.0×`).
  - **Fix:** Added an in-plane `1"` aluminum crossbar at `Z = 228 mm` carrying twin stacked `S608-2RS` bearings tangent to the crown backplate (`Y = 22 mm, Z = 257 mm`), and widened the 6 spokes to `32 mm` with `R = 8 mm` hub / `R = 16 mm` rim fillets.
  - **Result:** Axial separation dropped **97×** (`7.20 → 0.074 mm`), hub/spoke stress dropped **55%** (`39.3 → 17.7 MPa`, `SF = 2.3×` peak / `4.5×` normal). See [system/fem/README.md](fem/README.md).

---

## 3. Thin-Wall `1/16"` Aluminum Frame & Anti-Crush Reinforcement
- **Why `1" × 1" × 1/16"` 6063-T5 Closed Square Tube:** Readily available in a single 6–8 ft stick at Home Depot with `SF ≈ 6–10×` in global bending (`~168 N·m` yield moment per tube vs. `100 N·m` reel load).
- **Governing Failure Mode:** Local `1/4"-20` bolt clamp preload (`5–8 kN`) would dimple hollow `1.59 mm` walls.
- **Fix:** Every blind tube socket (`AnchorFeet_ASA`, `FrontCornerBrackets_ASA`, `TopBushingBlock_1p5in_ASA`, `PortalMidClusters_ASA`) includes a monolithic `21.4 × 21.4 mm` integral ASA core, and all 13 non-blind pass-through bolt locations receive drop-in ASA anti-crush spacer blocks (`AlTube_AntiCrushBlocks_ASA`).

---

## 4. v6 Upgrade: Steel-Backed Structural Docking & Reaction Load Path
In `v4b/v5`, the pod docked via tapered ASA kinematic cones (`25.6°` half-angle) and integral printed ASA J-hook latch catches. Reviewing peak reaction loads (`100 N·m` stall + pitch overturning moment) motivated four structural upgrades in **`v6`** ([build_v6_crown_drive.py](cad/build_v6_crown_drive.py)):

1. **100% Steel-to-Aluminum Latch Catch Path (`LatchCatchBrackets_316SS`):**
   - Replaces printed ASA J-hooks with `1/8"` (`3.2 mm`) `316` SS L-brackets seated flush in `PortalMidClusters_ASA` front pockets (`Y = 14.3..17.5 mm`), bolted directly through the `1"` aluminum legs + anti-crush blocks via `3 × 1/4"-20` 316 SS bolts (`Z = 174, 208, 228 mm`), carrying the factory stamped stainless `POWERTEC 4002` catch plates. Zero printed polymer remains in primary latch tension.
2. **0° Cylindrical Steel Alignment Pins (`AlignmentPins_316SS`):**
   - Replaces `25.6°` ASA cones (which induced `+208 N` axial wedging push-out under lateral load and cantilevered ASA pin shear) with `2 × 3/8"` (`Ø9.525 mm`) `316` SS cylindrical shoulder bolts at `(X = ±75.0, Z = 228.0 mm)` bolted straight through the `1"` aluminum crossbar.
   - Retains exact-constraint **3-2-1 kinematics**: `-X` pod socket is a round `Ø9.80 mm` slip bore (locks `X` & `Z`); `+X` pod socket is a `Ø9.80 mm × ±2.0 mm` horizontally slotted stadium bore (locks `Z` while absorbing differential ABS/Al thermal expansion).
3. **Lower Back-Face Pitch Bumpers (`LowerPitchBumpers_ASA`):**
   - Twin leg-clamp compression bumpers at `Z = 128.0 mm` bearing flush against the flat lower pod back face (`Y = 18.0 mm`) cut the pitch overturning lever-arm amplification from `2.14×` to `1.61×`, reducing peak single-latch tension from `~832 N` to `~500 N`.
4. **Interior Pod Latch Backing Plates (`PodLatchBackingPlates_SS`):**
   - `2 × 1/8"` stainless/aluminum backing strips inside the `6 mm` ABS pod flanks spread the `4 × #10-24` latch bolt pull-through load across the flank wall.

---

## 5. Fastener & Corrosion Strategy (Hybrid US/Imperial)
- All CAD holes were standardized to **US/Imperial SAE** sizes (`1/4"-20`, `5/16"-18`, `3/8"-16`, `#10-24`, `#8-32`, `#6-32`, `#4-40`) so indoor `18-8` stainless hardware is available off the shelf at Home Depot while permanent outdoor hardware is ordered in **marine `316` stainless steel** with matching threads.
- **Only 1 Metric fastener remains:** `1 × M8 × 25–30 mm` for the factory-tapped `MY1016Z` steel shaft tip.
- All brass heat-set inserts (`#8-32` and `#6-32`) reside strictly on the dry indoor pod (preventing stainless galling with zero outdoor galvanic risk).
