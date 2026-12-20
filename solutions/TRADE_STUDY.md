# Drivetrain Solution Trade Study

*Auto-generated from the repository RDF ontology (`ontology/trade_study.py`). Do not hand-edit metrics here; update `solutions/*/solution.ttl` and regenerate.*

## 1. Candidate Solutions Overview

| Solution | Status | Drivetrain | Active Live Rev(s) | Readiness | Ratio | Min FEM SF | Pod Mass (kg) | Print Vol (cm³) |
|---|---|---|---|---|---|---:|---:|---:|
| **Crown Gear Drive** | `PoR` | 90-deg 55T ASA Crown Gear / 11T ABS Spur Pinion (5:1) | `v6` | `InProgress` | 5:1 | 1.80 | 4.9 | 4785 |
| **Cycloidal Drive** | `Exploring` | Coaxial Single/Dual-Stage Cycloidal Reducer | *(none yet)* | — | — | — | — | — |
| **Herringbone Inline Gear Drive** | `Exploring` | Parallel-Axis Double-Helical (Herringbone) Spur Reduction | *(none yet)* | — | — | — | — | — |

## 2. Requirement Verification Matrix (Live Revisions)

| Req ID | Priority | Requirement | Crown Gear Drive (`v6`) |
|---|---|---|---|
| `REQ-001` | `P0` | Motorized Reel & Unreel Operation | `Satisfied` |
| `REQ-002` | `P0` | Quick Fallback to Manual Cranking | `Satisfied` |
| `REQ-003` | `P0` | Peak Torque & Structural Safety Margin | `Satisfied` |
| `REQ-004` | `P0` | Poolside Durability & Removable Indoor Drive Pod | `Satisfied` |
| `REQ-005` | `P0` | In-House 3D Printability | `Satisfied` |
| `REQ-006` | `P0` | Wireless Deadman Safety & Reversal Dead-Time | `Partial` |
| `REQ-007` | `P0` | Self-Latching Power & Low-Battery Cutoff | `Partial` |
| `REQ-008` | `P1` | Accessible Hardware Sourcing & Serviceability | `Satisfied` |
