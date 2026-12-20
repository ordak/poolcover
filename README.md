# Pool Cover Motorized Reel Drive (`poolcover`)

Full-device repository for the motorized solar pool cover reel drive—structured around a formal **RDF/OWL/SHACL systems ontology** separating **(1) prior-existing physical context**, **(2) solution-agnostic requirements**, and **(3) competing drivetrain solutions & revisions**, alongside shared electronics/firmware and external vendor references.

## Repository Structure

```text
poolcover/
├── ontology/                     # Formal RDF/OWL schema, SHACL CI gate, & trade-study generator
│   ├── schema.ttl                # Light RDFS/OWL vocabulary (pc: namespace)
│   ├── shapes.ttl                # SHACL rules (P0 coverage, <= 2 live revs/solution, valid paths)
│   ├── validate.py               # Bazel py_test (//ontology:validate_test)
│   └── trade_study.py            # Generates solutions/TRADE_STUDY.md from the RDF graph
│
├── existing/                     # Pillar 1: Prior-existing physical context (immutable world)
│   └── existing.ttl              # VINGLI 18 ft reel, concrete pool deck, Ridgid 18V pack, printer
│
├── requirements/                 # Pillar 2: Solution-agnostic system requirements
│   ├── requirements.ttl          # Machine-validated requirements (REQ-001..REQ-008)
│   └── spec.md                   # Narrative requirements & load cases
│
├── solutions/                    # Pillar 3: Competing drivetrain solutions (max 2 live revs each)
│   ├── TRADE_STUDY.md            # Auto-generated comparison & verification matrix
│   ├── crown_gear/               # Plan of Record (PoR): 90° 55T ASA crown / 11T ABS pinion
│   │   ├── solution.ttl          # Metadata, revision pointers, metrics, requirement verifications
│   │   └── rev_v6/               # CAD, FEM, BOM, pod specs, renders, mfg exports
│   ├── herringbone_inline/       # Candidate: parallel-axis double-helical (herringbone) gearset
│   │   └── solution.ttl
│   └── cycloidal/                # Candidate: coaxial cycloidal reducer
│       └── solution.ttl
│
├── shared/                       # Solution-agnostic reusable subsystems
│   ├── INTERFACE.md              # M5Atom Lite + PRC-1 BLE + Power/BT + PWR_HOLD + Vbat PoR
│   ├── electronics/              # Power latch, Vbat sense, motor driver schematics
│   └── firmware/                 # m5atom/ (production) & prc1_poc/ (BLE HID POC)
│
├── reference/                    # Idempotent external vendor datasheets, measurements, & photos
│   ├── system/vingli/            # VINGLI reel docs & photos
│   └── pod/                      # MY1016Z motor, battery adapter, M5Atom/PRC-1 notes
│
└── tools/                        # Bazel rules, hil_tester, pre-push hook
```

## Quick Links
- **Prior-Existing Context:** [existing/existing.ttl](existing/existing.ttl)
- **System Requirements:** [requirements/spec.md](requirements/spec.md) · [requirements/requirements.ttl](requirements/requirements.ttl)
- **Solution Trade Study:** [solutions/TRADE_STUDY.md](solutions/TRADE_STUDY.md)
- **Active PoR (`crown_gear` `v6`):** [spec.md](solutions/crown_gear/rev_v6/spec.md) · [design_rationale.md](solutions/crown_gear/rev_v6/design_rationale.md) · [bom.md](solutions/crown_gear/rev_v6/bom.md) · [FEM](solutions/crown_gear/rev_v6/fem/README.md) · [FreeCAD v6](solutions/crown_gear/rev_v6/cad/pool_cover_reel_drive_v6_crown.FCStd)
- **Shared Electrical & Firmware Interface (PoR):** [shared/INTERFACE.md](shared/INTERFACE.md) · [PRC-1 POC](shared/firmware/prc1_poc/src/main.cpp)
- **Ontology & Validation:** [ontology/schema.ttl](ontology/schema.ttl) · [ontology/shapes.ttl](ontology/shapes.ttl) (`bazel test //ontology:validate_test`)
