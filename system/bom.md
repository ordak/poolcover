# System Bill of Materials (BOM) — `v6`

This document covers the **permanent outdoor module** (`Outdoor_Frame_and_CrownGear_ASA`), structural aluminum, filament, and rolls up the indoor drive pod BOM from [pod/bom.md](../pod/bom.md).

> **Sourcing Strategy (Hybrid US/Imperial):** All permanent outdoor pool-deck fasteners exposed to chlorinated air are specified in **marine `316` (`A4`) stainless steel** (ordered online from McMaster-Carr, BoltDepot, or HomeDepot.com) with nickel/marine anti-seize on all threads. Indoor pod fasteners use standard `18-8` (`304`) stainless steel (see [pod/bom.md](../pod/bom.md)).

---

## 1. Structural Aluminum & Shop Supplies (Home Depot)

| Status | Item | Spec / Dimensions | Qty | Where Used |
|---|---|---|---:|---|
| ⬜ To Order | **6063-T5 Hollow Square Aluminum Tube** | **`1" × 1" × 1/16"` wall** (`0.0625"`, closed 4-sided tube) | 1 × 8 ft stick (or 6 ft) | All 7 portal & crossbar pieces (`~5.5 ft` required) |
| ⬜ To Order | **Marine / Nickel Anti-Seize** | Small tube/brush | 1 | Mandatory on all stainless steel threads |
| ✅ Ordered | **Marine Polyurethane / Silicone Sealant** | UV-resistant | 1 tube | Seals blind outdoor ASA tube-socket mouths |

---

## 2. Permanent Outdoor Marine `316` Stainless Fasteners & v6 Docking Steel

| Status | Fastener / Hardware (**Marine `316` SS**) | Length / Spec | Exact Qty | Order Qty | Where Used |
|---|---|---|---:|---:|---|
| ⬜ To Order | **Concrete Deck Anchors** | `3/8" × 2-1/4"` to `2-3/4"` 316 SS wedge/Tapcon + shims | 4 | 4–8 | `AnchorFeet_ASA` (2) + `FrontCornerBrackets_ASA` (2) |
| ⬜ To Order | **`1/4"-20 × 2"` Hex / SHCS Bolts** | 316 SS | 17 | 25 | `AnchorFeet` (4), `FrontCorners` (4), `PortalMidClusters` crossbar (2), `LowerPitchBumpers` (2), `CenterClevis` (1), `TopBushingBlock` (2), `CrownShroud` lower tabs (2) |
| ⬜ To Order | **`1/4"-20 × 2"` Flat-Head CSK Bolts** *(v6)* | 316 SS | 6 | 10 | Clamps `LatchCatchBrackets_316SS` flush through `PortalMidClusters_ASA` + `1"` Al legs at `Z = 174, 208, 228 mm` (3 per side) |
| ⬜ To Order | **`1/4"-20 × 1"` Hex / SHCS Bolts** | 316 SS | 6 | 10 | `CrownGearShroud` upper tabs (2) + `FactoryWheelStubAdapter` flange (4) |
| ⬜ To Order | **`1/4"-20` Nyloc Locknuts** | 316 SS | 29 | 40 | All outdoor `1/4"-20` frame, docking, shroud & adapter bolts |
| ⬜ To Order | **`1/4"` Fender Washers (`OD >= 3/4"`)** | 316 SS | 58 | 60–100 | Under nuts/heads on all ASA-clamped `1/4"-20` joints |
| ⬜ To Order | **`5/16"-18 × 4"` Hex Bolts + Nylocs + Fender Washers** | 316 SS | 2 sets | 4 sets | Orthogonal `CrownGear_55T_ASA` hub cross-bolts (`Ø78 mm` hub) |
| ⬜ To Order | **`3/8"-16 × 5-1/2"` (or `6"`) Bolt + Nyloc + Belleville Springs** | 316 SS + `2–4 × 3/8"` Belleville disc springs | 1 set | 1 set | Central compression reinforcement through `FactoryWheelStubAdapter_ASA` |
| ⬜ To Order | **`3/8"` (`Ø9.525 mm`) Cylindrical Alignment Pins / Shoulder Bolts** *(v6)* | 316 SS, `~2-1/4"` overall (`10.5 mm` nose protrusion + `2 mm` lead-in chamfer) + Nylocs | 2 sets | 2 sets | `AlignmentPins_316SS` at `(X = ±75, Z = 228 mm)` through `1"` Al crossbar |
| ⬜ To Order | **`1/8"` 316 SS L-Angle Stock (for `LatchCatchBrackets_316SS`)** *(v6)* | `1/8"` (`3.2 mm`) thick 316 SS, fabricated to `66 mm` tall × `15 mm / 21.7 mm` legs + `#8/#10` catch screws | 2 | 2 | Recessed into `PortalMidClusters_ASA`; mounts factory `POWERTEC 4002` SS catch plates |
| ⬜ To Order | **`5/16"` (or `Ø8 mm`) × `1-1/2"` Precision Shoulder Bolt + Nyloc** | 316 SS (`Ø7.94–8.00 mm` shoulder) | 1 | 2 | Axle for twin stacked `S608-2RS` bearings in `CrownThrustRoller_CenterClevis_ASA` |
| ⬜ To Order | **`5/16" × 2-1/4"` to `2-1/2"` Quick-Release Clevis / Detent Pin** | 316 SS | 1 | 1 | Retains factory VINGLI 12.5" handwheel on `FactoryWheelStubAdapter_ASA` |

---

## 3. Outdoor Bearings & PTFE Wear Components

| Status | Item | Spec / Dimensions | Qty | Where Used |
|---|---|---|---:|---|
| ⬜ To Order | **`S608-2RS` 440C Stainless / Hybrid Ceramic Bearings** | `8 × 22 × 7 mm`, marine grease | 2 | Twin stacked crown gear rear backup thrust rollers |
| ⬜ To Order | **`Ø8 mm` (or `5/16"`) Inner-Race Shim Washers** | `0.5–1.0 mm` thick SS (`OD ~11–12 mm`) | 2 | Separates stacked `S608-2RS` inner races on clevis axle |
| ⬜ To Order | **PTFE / Delrin Flanged Bushing** | `Ø38.5 mm` (`1.5"`) ID × `Ø46.1 mm` OD × `40 mm` L (`Ø54.1 × 3 mm` flange) | 1 | `TopBushing_Sleeve_1p5in` (McMaster `1-1/2"` ID flanged sleeve bearing or machined PTFE — tweak `TopBushingBlock` bore if using `1.750"` OD COTS part) |
| ⬜ To Order | **PTFE Thrust Washer** | `Ø39.1 mm` (`1.5"`) ID × `Ø82 mm` OD × `2.0 mm` (`3/32"`) thick | 1 | `ThrustWasher_PTFE_or_ASA` behind crown gear hub |
| ⬜ To Order | **Thin 316 SS Thrust Wear Ring** *(Recommended)* | `~1.0 mm` thick 316 SS ring/strip at `R = 153 mm` | 1 | Bonded to crown gear backplate under `S608-2RS` rollers |

---

## 4. 3D Printing Filament (Outdoor Module)

| Status | Material | Color / Spec | Qty | Notes |
|---|---|---|---:|---|
| ⬜ To Order | **ASA (`1.75 mm`)** | **Light Gray or White**, UV-stabilized | 3–4 kg | Outdoor module (`~3,300+ cm³` CAD → `~2.0–2.8 kg` printed + supports/fit coupons) |

---

## 5. Sub-Assembly BOM Rollup
- **Indoor Drive Pod, Motor, Battery, Latches, ABS Filament & Electronics:** See [pod/bom.md](../pod/bom.md).
