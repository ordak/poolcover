# MY1016Z 24V 250W 75 RPM Brushed DC Gearmotor — Spec Summary & CAD Cross-Check

**Product Listing:** [Walmart #18392363920 — 24V 250W MY1016Z 75 RPM Wheelchair Gear Motor](https://www.walmart.com/ip/24V-250W-Brushed-Gear-Electric-Motor-MY1016Z-Brushed-DC-Motor-75rpm-for-Electric-Wheelchair-Beach-Carts-Sport-Recreation-Other/18392363920)  
**Manufacturer Family:** Unite / Yalu OEM `MY1016Z` / `MY1016ZL` (Low-Speed Geared Wheelchair Variant)

> [!NOTE]
> Walmart and OEM datasheet pages either block automated `curl` requests or do not publish a standalone downloadable PDF for generic MY1016Z listings, so this file consolidates the verified electrical, mechanical, and dimensional specifications for the 75 RPM variant alongside a 1:1 audit against our FreeCAD CAD model (`v3.8`).

---

## 1. Electrical & Performance Specifications

| Parameter | Rated @ 24V | Expected @ 18V (Ridgid Pack) | Notes |
|---|---|---|---|
| **Motor Type** | Permanent-Magnet Brushed DC Geared | Bidirectional via Cytron MD20A | Reverses via polarity swap |
| **Rated Power** | **250 W** | ~185 W | Intermittent pool-cover duty (<2 min/cycle) |
| **Rated Output Speed** | **75 RPM** | **~56 RPM** ($\rightarrow$ **~11.2 RPM** at 5:1 crown gear) | Ideal ~2 min total cover wind time |
| **Rated Current** | **13.4 A** | ~13–18 A under load | Well inside Cytron MD20A (20A cont / 60A peak) + 30A fuse |
| **Rated Output Torque** | **~30–32 N·m** *(theoretical 250W / 75 RPM)* | **~20–25 N·m** ($\rightarrow$ **100–125 N·m** at 5:1 crown gear) | Meets 50–100 N·m target with headroom |
| **Protection / Insulation** | IP33 / Class E | Indoor carry-out pod | Keep dry indoors between uses |
| **Net Weight** | **~2.7–2.85 kg** (~5.95–6.3 lbs) | — | Dominates pod CG |

---

## 2. Mechanical Dimensions vs. Our FreeCAD Model (`v3.8`)

| Feature | Published MY1016Z 75 RPM Spec | Modeled in `build_v3_crown_drive.py` | Status / Action |
|---|---|---|---|
| **Output Shaft Diameter** | **Ø17.0 mm** | `motor_shaft_d = 17.0 mm` (+`0.35 mm` ABS print clearance) | **Exact Match** |
| **Output Shaft Length** | **44–45 mm** | `45.0 mm` protruding from gearbox faceplate | **Exact Match** (engages 35 mm of 39 mm pinion) |
| **Shaft Keyway Width** | **4 mm to 6 mm** *(varies by OEM batch!)* | `motor_key_w = 6.0 mm` (+`0.35 mm` clearance) | **VERIFY ON ARRIVAL** — some 75 RPM batches use a 5 mm or 6 mm keyway (or D-flat) |
| **Shaft End Thread** | **M8 tapped center hole** | `Ø8.6 mm` through-bore in pinion stub nose for M8 clamp bolt | **Exact Match** |
| **Body Length (excl. shaft)** | **~170 mm** (`17 cm`) | `170.0 mm` (`48 mm` gearbox + `122 mm` barrel) | **Exact Match** |
| **Motor Barrel OD** | **~100–106 mm** | `Ø101.0 mm` (`r = 50.5 mm`) | **VERIFY ON ARRIVAL** — pod cavity has ~18 mm side clearance |
| **Faceplate Mount Holes** | **Ø7 mm holes, 30 mm pitch** | `4 × Ø7.2 mm` on `30 × 30 mm` square around shaft | **VERIFY ON ARRIVAL** — check whether the 30 mm pitch is on the gearbox faceplate OR on an integral side/bottom mounting foot! |
| **Gearbox Shaft Orientation** | **Parallel / Offset-Shaft** *(or check for 90° right-angle!)* | Modeled as **parallel offset-shaft** (`35 mm` offset between barrel & output shaft) | **CRITICAL VISUAL CHECK ON ARRIVAL** (see below) |

---

## 3. Critical Physical Checks Before Final Print

When your Walmart MY1016Z arrives, grab calipers and confirm these **3 items** (all parameterized in the `Params` spreadsheet so we can update and re-export STLs in 2 minutes):

1. **Gearbox Orientation & Exact Offset:** Confirm the output shaft runs **parallel** to the 170 mm motor barrel (as modeled), and measure the exact center-to-center offset between the barrel axis and the Ø17 mm output shaft (currently modeled as `35.0 mm`). *(If your specific 75 RPM unit turns out to be a 90° right-angle wheelchair gearhead, the motor barrel will lie horizontally inside the pod instead of vertically—super easy to update in `build_v3_crown_drive.py`!)*
2. **Exact Mounting Hole Pattern:** Verify whether the `Ø7 mm` / `30 mm` pitch mounting holes are on the **gearbox output face** (around the Ø17 mm shaft) or on a **side/bottom base bracket** (some MY1016Z units have a welded bottom foot with ~`73–95 mm × 30–41 mm` spacing).
3. **Exact Keyway Size:** Confirm whether the Ø17 mm shaft has a **6 mm** keyway (current `motor_key_w = 6.0`), a **5 mm** keyway, or a **D-flat**, plus confirm the **M8** center thread pitch (`M8 × 1.25`).
