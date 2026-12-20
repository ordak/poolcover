# System Requirements (Solution-Agnostic)

This directory defines **Pillar 2** of the repository: what the motorized pool cover reel drive *must do*, independent of whether the drivetrain uses a crown gear, herringbone inline gearset, or cycloidal drive.

The formal machine-validated requirements live in [requirements.ttl](requirements.ttl) and are linked to prior-existing interfaces in [existing/existing.ttl](../existing/existing.ttl).

## Core Requirements Summary

| ID | Priority | Requirement | Target / Verification Basis |
|---|---|---|---|
| `REQ-001` | `P0` | **Motorized Reel & Unreel** | Bidirectional drive of the 18 ft VINGLI reel at `~5–15 RPM` (`50 N·m` nominal) from a Ridgid 18V battery pack |
| `REQ-002` | `P0` | **Quick Fallback to Manual Cranking** | Tool-free transition (`< 30 s`) to the factory 12.5" VINGLI handwheel when pod is removed or unpowered |
| `REQ-003` | `P0` | **Peak Torque & Structural Margin** | Survive `100 N·m` peak reel torque (2× nominal) without tooth skip or failure; FEM `SF >= 1.5×` |
| `REQ-004` | `P0` | **Poolside Durability & Removable Pod** | Outdoor module uses UV-stabilized ASA, 6063-T5 Al, 316 SS, PTFE; motor/battery/electronics store indoors |
| `REQ-005` | `P0` | **In-House 3D Printability** | Every printed part fits inside the Anycubic Kobra S1 Max `350 × 350 × 350 mm` bed with `0.000 mm³` CAD overlap |
| `REQ-006` | `P0` | **Wireless Deadman Safety & Reversal Lockout** | Momentary PRC-1 BLE hold-to-run, immediate stop on release/disconnect, hardcoded `2.0 s` reversal dead-time ([shared/INTERFACE.md](../shared/INTERFACE.md)) |
| `REQ-007` | `P0` | **Self-Latching Power & Low-Battery Cutoff** | Momentary Power pushbutton + `PWR_HOLD` latch + `Vbat` low-voltage auto power-off ([shared/INTERFACE.md](../shared/INTERFACE.md)) |
| `REQ-008` | `P1` | **Accessible Sourcing & Serviceability** | Standard US/Imperial fasteners (`18-8` SS indoors / `316` SS outdoors) + brass heat-set inserts on service covers |
