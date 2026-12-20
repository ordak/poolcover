# Pool Cover Motorized Reel Drive (`poolcover`)

Full-device repository for the motorized solar pool cover reel drive—covering system architecture, mechanical CAD & FEM, manufacturing exports, electronics, M5Atom Lite firmware, and test harnesses.

## Repository Structure

This repository uses a shallow **assembly hierarchy** for device deliverables (`system/` → `pod/` → `pod/electronics/` & `pod/firmware/`) alongside top-level **shared references** (`reference/`) and **tooling/test infra** (`tools/`).

```text
poolcover/
├── system/                     # L0: Whole device (reel frame + bull gear + pod integration)
│   ├── spec.md                 # System-level requirements
│   ├── design_rationale.md     # System-level trade-offs & architecture
│   ├── bom.md                  # Full-system BOM (rolls up pod/bom.md)
│   ├── cad/                    # Top-level assembly FreeCAD (.FCStd) & build scripts
│   ├── mfg/                    # Manufacturing outputs: step/ and print/ (.3mf, .gcode.zip)
│   └── fem/                    # Curated FEM summary tables & renders
│
├── pod/                        # L1: Motor pod assembly
│   ├── spec.md                 # Motor pod mechanical/interface spec
│   ├── design_rationale.md     # Gear geometry, thrust roller, housing decisions
│   ├── bom.md                  # Motor pod BOM (rolls up electronics/bom.md)
│   ├── cad/                    # Pod FreeCAD models & build scripts
│   ├── mfg/                    # Manufacturing outputs: step/ and print/ (.3mf, .gcode.zip)
│   ├── fem/                    # Curated FEM summary tables & renders
│   ├── electronics/            # L2: Electronics subframe (power latch, Vbat sense, motor driver)
│   │   ├── spec.md
│   │   ├── design_rationale.md
│   │   ├── bom.md
│   │   └── schematics/
│   └── firmware/               # L3: Embedded software
│       ├── m5atom/             # Production M5Atom Lite motor controller (HAL + host unit tests)
│       └── prc1_poc/           # Archived PRC-1 BLE HID pairing & button-press POC
│
├── reference/                  # Shared vendor datasheets, measurements, & photos
│   ├── system/
│   │   └── vingli/             # VINGLI reel docs & photos
│   └── pod/
│       ├── motor_my1016z/      # MY1016Z motor spec, hole-pattern PDFs, & photos
│       ├── battery_adapter/    # Battery adapter specs & photos
│       └── m5atom_prc1/        # M5Atom Lite & PRC-1 remote reference notes
│
└── tools/                      # Cross-cutting tooling & test infrastructure
    └── hil_tester/             # Back-to-back M5Atom hardware-in-the-loop fixture & runner
```

## Quick Links
- **System Spec, Rationale & BOM (`v6`):** [system/spec.md](system/spec.md) · [system/design_rationale.md](system/design_rationale.md) · [system/bom.md](system/bom.md)
- **Master FreeCAD Assembly (`v6`):** [system/cad/pool_cover_reel_drive_v6_crown.FCStd](system/cad/pool_cover_reel_drive_v6_crown.FCStd) · [build_v6_crown_drive.py](system/cad/build_v6_crown_drive.py)
- **FEM Summaries:** [system/fem/README.md](system/fem/README.md) · [pod/fem/README.md](pod/fem/README.md)
- **Motor Pod Spec, Rationale & BOM:** [pod/spec.md](pod/spec.md) · [pod/design_rationale.md](pod/design_rationale.md) · [pod/bom.md](pod/bom.md)
- **Pod Electrical & Firmware Interface Spec:** [pod/INTERFACE.md](pod/INTERFACE.md)
- **PRC-1 BLE Proof of Concept:** [pod/firmware/prc1_poc/src/main.cpp](pod/firmware/prc1_poc/src/main.cpp)
