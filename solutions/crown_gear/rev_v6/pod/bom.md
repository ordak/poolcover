# Motor Pod Bill of Materials (BOM) — `v6`

Covers `Indoor_Vertical_Pod_ABS`, `MotorCradle_Hatch_ABS`, `Pinion_11T_Spur_ABS`, `ElectronicsCartridge_ABS`, `ElectronicsCartridge_Door_ABS`, drivetrain hardware, and pod-level electrical components aligned with [shared/INTERFACE.md](../../../../shared/INTERFACE.md). Rolled up by [bom.md](../bom.md).

---

## 1. Major COTS Assemblies & Electronics (Core)

| Status | Item | Spec / Model | Qty | Notes |
|---|---|---|---:|---|
| ✅ Ordered | **Gearmotor** | `MY1016Z` 24V 250W 75 RPM brushed gearmotor (`Ø17 mm` keyed shaft) | 1 | Run at 18V; verify `6 × 6 mm` steel key is included in box |
| ✅ Ordered | **Battery Adapter** | TerraFirma Ridgid 18V 6-hole battery adapter (`10 AWG` leads) | 1 | Mounted terminals-down on pod front face (`6 × #8-32`) |
| ✅ Ordered | **Microcontroller** | `M5Stack ATOM Lite` (`ESP32-PICO-D4`) | 1 | `3.3 V` logic only — see [shared/INTERFACE.md](../../../../shared/INTERFACE.md) |
| ✅ Ordered | **Motor Driver** | `Cytron MD20A` (20A continuous brushed DC driver) | 1 | Mounted on cartridge rear wall (`4 × #4-40`) |
| ✅ Ordered | **DC/DC Buck Converter** | `DFR0831` 5V buck converter (`18 V → 5 V`) | 1 | Powers ATOM Lite |
| ✅ Ordered | **Lever Connectors** | `WAGO 221-413` 3-port lever clamps (`12–24 AWG`) | 2+ | Wire `10 AWG` TerraFirma leads directly to 30A fuse / MD20A terminals (or add `WAGO 221-613`) |
| ⬜ To Order | **BLE Remote** | `PRC-1` Bluetooth HID media remote | 1 | Controls Fwd/Rev (`Vol+`/`Vol-`) & 8 speed presets (`Fwd`/`Rev`) |

---

## 2. Indoor Pod Fasteners (`18-8` Stainless Steel — Home Depot In-Store)

| Status | Fastener (`18-8` SS) | Length / Head | Exact Qty | Buy Qty | Where Used |
|---|---|---|---:|---:|---|
| ⬜ To Order | **`1/4"-20` Hex / SHCS Bolts + Nylocs + Washers** | `1-3/4"` or `2"` | 4 sets | 8 sets | `MY1016Z` 4 cast lugs through `15.5 mm` standoffs + `8 mm` bulkhead |
| ⬜ To Order | **`#10-24` Pan / Machine Screws + Nylocs + Washers** | `3/4"` or `1"` | 8 sets | 15 sets | `2 × POWERTEC 4002` latch bases through pod flanks + `PodLatchBackingPlates_SS` |
| ⬜ To Order | **`#8-32` Flat-Head (CSK) Machine Screws** | `1/2"` or `5/8"` | 11 | 25 | `ElectronicsCartridge_ABS` flange (5) + `MotorCradle_Hatch_ABS` bottom (6) |
| ⬜ To Order | **`#8-32` Flat-Head or SHCS Machine Screws** | `5/8"` or `3/4"` | 4 | 10 | `PinionShroud_ABS` front half-dome (4) |
| ⬜ To Order | **`#8-32` Pan-Head Screws + Nylocs + Fender Washers** | `3/4"` or `1"` | 6 sets | 10 sets | TerraFirma Ridgid 18V 6-hole battery adapter on pod front face |
| ⬜ To Order | **`#6-32` Flat-Head (CSK) Machine Screws** | `3/8"` | 5 | 20 | `ElectronicsCartridge_Door_ABS` (5) |
| ⬜ To Order | **`#4-40` Pan-Head Machine Screws** | `3/8"` | 4 | 10 | `Cytron_MD20A` PCB to cartridge rear standoffs (4) |
| ⬜ To Order | **`M8 × 25–30 mm` Bolt + Large Fender Washer** *(ONLY Metric bolt)* | `M8 × 1.25` (verify on motor) | 1 set | 2 sets | Clamps `Pinion_11T_Spur_ABS` to internal `M8` thread in MY1016Z shaft |

---

## 3. Specialty Mechanical, Heat-Set Inserts, Latches & Backing Plates

| Status | Item | Spec / Dimensions | Qty | Where Used |
|---|---|---|---:|---|
| ⬜ To Order | **`#8-32` Brass Heat-Set Inserts** | Standard (`~6–8 mm` L, for `Ø5.6 mm` ABS pocket) | 15 (50-pk) | Cartridge bay collar (5), `PinionShroud` (4), `MotorCradle_Hatch` (6) |
| ⬜ To Order | **`#6-32` Brass Heat-Set Inserts** | Standard (`~5–6 mm` L, for `Ø4.8 mm` ABS pocket) | 5 (50-pk) | `ElectronicsCartridge_Door` corner bosses (5) |
| ⬜ To Order | **`POWERTEC 4002` (`GH-4002`) Draw Latches** | Triangular `Ø4.0 mm` wire-loop, **stainless steel** (incl. factory SS catch plates) | 2 (1 pair) | Pod flanks at `Z = 208 mm`; factory catch plates mount on `LatchCatchBrackets_316SS` |
| ⬜ To Order | **`1/8"` SS / Al Flat Bar (`PodLatchBackingPlates_SS`)** *(v6)* | `3.2 × 46 × 30 mm` (drilled for `4 × #10-24`) | 2 | Interior backing strips behind latch bolts inside `6 mm` ABS pod flanks |
| ⬜ To Order | **Battery Backing Plate** *(Optional)* | `1/16"–1/8"` Al or steel flat bar (`~2.8" × 4.2"`) | 1 | Inside pod front wall behind `6 × #8-32` TerraFirma bolts (or use `#8` fender washers) |
| ⬜ To Order | **`6004-2RS` Ball Bearing** | `20 × 42 × 12 mm`, double-sealed | 1 | Upper `Pinion_11T_Spur_ABS` straddle support in pod dome |
| ⬜ To Order | **`6 × 6 mm` Steel Shaft Keystock** *(Check motor box first)* | `6 × 6 × ~35 mm` steel key | 1 | Keys `Pinion_11T_Spur_ABS` to `MY1016Z` shaft |

---

## 4. Panel Controls, Protection, Wiring & Sealing (Aligned with `INTERFACE.md`)

*(Detailed schematic-level power-latch & `Vbat` divider passives will live in `pod/electronics/bom.md`.)*

| Status | Item | Spec / Rating | Qty | Notes / Where Used |
|---|---|---|---:|---|
| ⬜ To Order | **Sealed Momentary Pushbuttons (Power & BT Pair)** | IP65/IP67 panel-mount momentary NO switches | 2 | `GPIO 21` (Power / boot hold-up) and `GPIO 25` (BT Pair) — **replaces legacy rocker switch** |
| ⬜ To Order | **Panel-Mount Indicator LEDs (Power & BT)** | IP65/IP67 panel-mount LEDs + `220–330 Ω` series resistors | 2 | `GPIO 22` (Power LED) and `GPIO 19` (Bluetooth LED) |
| ⬜ To Order | **Power-Latch & `Vbat` Sense Subcircuit** | High-side FET switch, RC boot hold-up (`~1.0–1.5 s`), `Vbat` resistor divider (`≤ 3.0 V` @ max `Vbat`) + `0.1 µF` filter cap | 1 set | `GPIO 23` (`PWR_HOLD`) & `GPIO 33` (`Vbat` ADC) — see [shared/electronics/](../../../../shared/electronics/) |
| ⬜ To Order | **Waterproof Inline `30 A` ATC Fuse Holder + Fuses** | `10–12 AWG` leads + `30 A` ATC blade fuses | 1 + 5 fuses | Mounted on electronics cartridge floor |
| ⬜ To Order | **High-Current Power Disconnect / E-Stop** | Rated `>= 30 A` DC (e.g., Anderson/XT60 or disconnect switch) | 1 | Physical battery-bus LOTO disconnect |
| ⬜ To Order | **`12 AWG` Silicone/XLPE Wire** | Red & Black (`>= 30 A` ampacity) | 5 ft each | Battery → 30A fuse → power FET → MD20A → MY1016Z |
| ⬜ To Order | **`22–24 AWG` Logic Wire + Consumables** | Hookup wire, ferrules, keyed JST/XT plugs, heat-shrink, `2 × 10 kΩ` pull-downs (`PWM`/`DIR`) | 1 set | `3.3 V` logic & safe boot-state pull-downs |
| ⬜ To Order | **Snap-In Rubber Wire Grommet** | `Ø14 mm` (`9/16"`) hole, `2.4 mm` panel groove, `~10–11 mm` ID | 2 | Pod front wall at `(X = +2, Z = 140)` beside TerraFirma terminal end |
| ⬜ To Order | **Bimetallic Thermal Cutout** *(Optional)* | `75–85 °C` NC snap-action thermal switch | 1 | Strapped to `MY1016Z` barrel |
| ⬜ To Order | **EPDM / Silicone O-Ring Cord + Desiccant Packs** | `Ø1.5–2.0 mm` cord (`~20"`) + `5–10 g` silica gel packs | 1 set | Cartridge door splash gasket + pod moisture control |

---

## 5. 3D Printing Filament (Indoor Pod)

| Status | Material | Color / Spec | Qty | Notes |
|---|---|---|---:|---|
| ⬜ To Order | **ABS (`1.75 mm`)** | **Light Gray or White** | 2 kg | Pod tub, motor hatch, pinion, shroud, cartridge, door (`~1,485 cm³` CAD → `~1.0–1.3 kg` printed) |
