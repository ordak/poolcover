# Motor Pod Specification (`Indoor_Vertical_Pod_ABS`)

**Master CAD Assembly:** [cad/pool_cover_reel_drive_v6_crown.FCStd](../cad/pool_cover_reel_drive_v6_crown.FCStd)  
**Parametric Builder:** [cad/build_v6_crown_drive.py](../cad/build_v6_crown_drive.py)  
**Electrical & Firmware Interface (PoR):** [shared/INTERFACE.md](../../../../shared/INTERFACE.md)  
**Vendor References:** [MY1016Z Motor](../../../../reference/pod/motor_my1016z/MY1016Z_24V_250W_75RPM_spec_and_cad_check.md), [Battery Adapter Photos](../../../../reference/pod/battery_adapter/photos/)

---

## 1. Overview & Mass Budget

The removable indoor drive pod houses the brushed gearmotor, Ridgid 18V battery mount, 11T spur pinion + upper straddle bearing, and modular slide-in electronics cartridge. Stored indoors between uses (`~4.8–5.0 kg` loaded: `~2.4 kg` MY1016Z + `~1.1 kg` Ridgid 8.0 Ah battery + `~0.7 kg` printed ABS + `~0.6 kg` hardware & electronics).

---

## 2. Mechanical Interfaces

### 2.1 Docking & Exact-Constraint Alignment (`v6` Steel-Backed)
- **Guide Rails:** Elevated bind-free `45°` captive dovetail shoes (`Z = 170..192 mm`, `1.2 mm`/side clearance) sliding horizontally (`-Y`) onto `PortalMidClusters_ASA`.
- **3-2-1 Cylindrical Steel Pin Sockets (`X = ±75.0, Z = 228.0 mm`, `Y = 18.0..30.5 mm`):**
  - Mates with `3/8"` (`Ø9.525 mm`) `316` SS cylindrical pins (`AlignmentPins_316SS`) with `0°` engagement (zero axial wedging).
  - `-X` Master Round Bore: `Ø9.80 mm` (`0.14 mm`/side slip fit — locks `X` & `Z`).
  - `+X` Slotted Stadium Bore: `Ø9.80 mm × ±2.0 mm` horizontal slot (locks `Z` while absorbing ABS/Al thermal expansion).
- **Latching:** Two `POWERTEC 4002` (`GH-4002`) stainless triangular-loop draw latches (`Ø4.0 mm` wire loop) on `15.98°` slanted flanks (`Z = 208 mm`), backed internally by `1/8"` stainless/Al backing plates (`PodLatchBackingPlates_SS`).
- **Lower Pitch Contact:** Flat lower back face (`Y = 18.0 mm`) bears against `LowerPitchBumpers_ASA` at `Z = 128 mm`, reducing peak single-latch tension under stall.

### 2.2 Motor, Pinion & Battery Mounts
- **MY1016Z Gearmotor:** Bolted to an `8.0 mm` full-span horizontal bulkhead diaphragm (`Z = 227.5..235.5 mm`, `X = -135..+135 mm`) via `4 × 1/4"-20` bolts through `15.5 mm` standoffs. Installed from below through `MotorCradle_Hatch_ABS` (`6 × #8-32` flush CSK screws into brass heat-set inserts, `16 mm` deep `Ø103.1 mm` self-aligning barrel socket).
- **Pinion & Upper Support:** `Pinion_11T_Spur_ABS` keyed to the `Ø17 mm` motor shaft with a **separate `6 × 6 mm` steel key** (`R = 0.8 mm` filleted keyway, retained by `1 × M8` bolt into the factory shaft tip) and straddle-supported above by an axially floating `6004-2RS` bearing inside the master pinion dome (`PinionShroud_ABS` removable front cap, `4 × #8-32` brass inserts).
- **TerraFirma Ridgid 18V 6-Hole Battery Mount (Caliper-Verified):**
  - Mounted **terminals-down** centered at `X = -46.0 mm`, resting on split exterior compression shelf pads at `Z = 113.8 mm` (`36 mm` center wire channel).
  - 6 × `#8-32` bolt pattern: Bottom pair `X = -72.5, -19.5 mm @ Z = 135.0 mm`; Middle pair `X = -67.5, -24.5 mm @ Z = 177.0 mm`; Top pair `X = -67.5, -24.5 mm @ Z = 214.0 mm`.
  - `Ø14 mm` snap-in rubber grommet (`2.4 mm` panel land) at `(X = +2.0, Z = 140.0 mm)` for the `2 × 10 AWG` battery leads.

### 2.3 Modular Slide-In Electronics Cartridge & Control Panel (PoR Alignment)
- **Conformal L-Shaped Cartridge (`ElectronicsCartridge_ABS` + `ElectronicsCartridge_Door_ABS`):**
  - Slides into the pod's `+X` front bay (`5 × #8-32` CSK screws into brass heat-set inserts in an `8.5 mm` monolithic collar); wire-free front service door (`5 × #6-32` CSK screws into `Ø8.5 mm` OD brass insert bosses).
  - Houses `Cytron MD20A`, `M5Stack ATOM Lite`, `DFR0831` 5V buck converter, power-latch / `Vbat` sense circuitry, `30 A` inline ATC fuse holder, and `WAGO` distribution.
- **Control Panel Plan of Record ([shared/INTERFACE.md](../../../../shared/INTERFACE.md)):**
  - **No rocker switch.** Operator controls are **PRC-1 BLE remote** (`Vol+`/`Vol-` momentary Fwd/Rev, `Fwd`/`Rev` 8-step speed presets) plus panel-mounted **Power pushbutton (`GPIO 21`)**, **BT Pair pushbutton (`GPIO 25`)**, **Power LED (`GPIO 22`)**, and **BT LED (`GPIO 19`)** with external self-latching power cutoff (`GPIO 23` `PWR_HOLD`) and `Vbat` low-voltage cutoff (`GPIO 33`).
  - > **Open CAD Follow-Up:** `system/cad/build_v6_crown_drive.py` still carries the legacy `RockerSwitch_FWD_OFF_REV` (`29 × 21 mm`) front-panel cutout placeholder. Update this cutout to the PoR Power/BT pushbuttons and LEDs before final pod STL export.

---

## 3. Printable Pod Part Inventory (`Indoor_Vertical_Pod_ABS`)

| Object Name | Material | Solids | Print Orientation & Slicing Notes |
|---|---|---:|---|
| `DrivePod_Tub_Arc_ABS` | Light ABS | 1 | **Print flat on `Y = 18 mm` back face** so continuous XY perimeters wrap both handle loops; `5` walls, `30%` gyroid, **`100%` local infill modifier on handle loops & buttresses** |
| `MotorCradle_Hatch_ABS` | Light ABS | 1 | Conformal `6 mm` curved bottom plate + `16 mm` barrel socket + `6 × #8-32` CSK holes |
| `Pinion_11T_Spur_ABS` | ABS | 1 | `7` walls / `50%+` infill; `R = 0.8 mm` filleted `6.35 mm` keyway (uses separate steel `6 × 6 mm` key) |
| `ElectronicsCartridge_ABS` | Light ABS | 1 | Skeletonized L-sled (`~63 cm³`, ~1 hr print); `5 × #8-32` flange, `5 × #6-32` brass insert bosses, `4 × #4-40` MD20A standoffs |
| `PinionShroud_ABS` | Light ABS | 1 | Removable front half of master pinion dome; `4 × #8-32` recessed counterbored bolts |
| `ElectronicsCartridge_Door_ABS` | Light ABS | 1 | Wire-free flush L-door (`~24 cm³`); `5 × #6-32` CSK screws |
| `PodLatchBackingPlates_SS` | `1/8"` SS / Al | 2 | Non-printed metal backing strips (`3.2 × 46 × 30 mm`) inside pod flanks |

---

## 4. Pod Renders

- Front bay & smiling body: [v5_01_front_assembled.png](cad/renders/v5_01_front_assembled.png)
- Exploded electronics cartridge & wire-free door: [v5_02_cartridge_exploded.png](cad/renders/v5_02_cartridge_exploded.png)
- Open-frame skeletonized cartridge sled: [v5_03_cartridge_open_frame.png](cad/renders/v5_03_cartridge_open_frame.png)
- Handle front buttresses & unobstructed hand windows: [v5_05_handle_fillets_front.png](cad/renders/v5_05_handle_fillets_front.png), [v5_07_handle_opening_clear.png](cad/renders/v5_07_handle_opening_clear.png)
