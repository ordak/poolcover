# Motor Pod CAD Reference

The motor pod (`Indoor_Vertical_Pod_ABS`) is built inside the unified top-level `v6` FreeCAD parametric assembly so all docking interfaces, gear-mesh clearances, and interference checks stay synchronized:

- **Master FreeCAD Assembly:** [system/cad/pool_cover_reel_drive_v6_crown.FCStd](../../system/cad/pool_cover_reel_drive_v6_crown.FCStd)
- **Parametric Builder Script:** [system/cad/build_v6_crown_drive.py](../../system/cad/build_v6_crown_drive.py)

## Pod Objects in `Indoor_Vertical_Pod_ABS`
- `DrivePod_Tub_Arc_ABS`
- `MotorCradle_Hatch_ABS`
- `Pinion_11T_Spur_ABS`
- `PinionShroud_ABS`
- `ElectronicsCartridge_ABS`
- `ElectronicsCartridge_Door_ABS`
- `PodLatchBackingPlates_SS`

> **Pending CAD Update:** `DrivePod_Tub_Arc_ABS` currently retains the legacy `RockerSwitch_FWD_OFF_REV` cutout placeholder on the front panel. Update the front-panel cutouts to the Plan-of-Record **Power/BT momentary pushbuttons and LEDs** per [pod/INTERFACE.md](../INTERFACE.md) before final STL export.

## Renders
See [renders/](renders/) for front bay, exploded cartridge, open-frame sled, and handle fillet views.
