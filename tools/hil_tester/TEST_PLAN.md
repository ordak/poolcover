# HIL & HILT Test Plan — M5Atom Lite Motor Controller

**Interface Spec (DUT):** [shared/INTERFACE.md](../../shared/INTERFACE.md)  
**Requirements Covered:** `REQ-006` (Wireless Deadman Safety & Reversal Dead-Time), `REQ-007` (Self-Latching Power & Low-Battery Cutoff)

---

## 1. Two-Tier Verification Strategy

1. **Tier 1 — Host Unit Tests (C++ GoogleTest + Fake HAL, Bazel CI):**
   - Exercises 100% of pure C++ state-machine logic, millisecond boundary conditions (`1999 ms` vs. `2000 ms`), voltage-sag debounce resets, and malformed inputs in `< 1 s` on every push.
2. **Tier 2 — HILT Bench Tests (Back-to-Back M5Atom Lite + Python `pytest`):**
   - A second M5Atom Lite (**HILT**) acts as a USB-serial-controlled hardware instrument driven by a host `pytest` runner.
   - Verifies real ESP32 hardware behavior: boot-to-`PWR_HOLD` latency, real `ADC1` calibration via `G25` 8-bit DAC, real LEDC PWM frequency & duty cycle via RMT, zero `DIR`-while-`PWM > 0` glitches, LED blink rates (`1.5 Hz` / `6 Hz`), and real NimBLE HID bonding/disconnects over the air.

---

## 2. Back-to-Back M5Atom Wiring (8 Signal Wires + `GND`)

*(Recommended: `1 kΩ` series protection resistors on the 8 signal lines. **Do NOT connect `5V`–`5V`** between the two USB-powered M5Atoms.)*

| DUT Pin (Function) | Dir | HILT Pin (Role) |
| :--- | :---: | :--- |
| `GND` | `↔` | `GND` *(common ground)* |
| `G26` (`Motor PWM`) | `→` | `G26` (RMT / pulse capture: frequency & duty %) |
| `G32` (`Motor DIR`) | `→` | `G32` (digital input + glitch watch) |
| `G22` (`Power LED`) | `→` | `G22` (digital input + blink-rate check) |
| `G19` (`BT LED`) | `→` | `G19` (digital input + `1.5 Hz` / `6 Hz` / solid / OFF check) |
| `G23` (`PWR_HOLD`) | `→` | `G23` (digital input + boot-to-latch latency) |
| `G33` (`Vbat ADC1`) | `←` | `G25` (**ESP32 8-bit DAC1** analog out, `0–3.3 V`) |
| `G21` (`Power Btn`) | `←` | `G21` (open-drain: `LOW` = press, Hi-Z = release) |
| `G25` (`BT Pair Btn`) | `←` | `G33` (open-drain: `LOW` = press, Hi-Z = release) |

---

## 3. Test Case Matrix

### 3.1 Boot, Self-Latching & User Power-Off (`G21`, `G22`, `G23`, `G33`)

| ID | Test Case | Host Unit (CI) | HILT Bench | Pass Criteria |
| :--- | :--- | :---: | :---: | :--- |
| `PWR-01` | Normal boot (`Vbat >= V_CUTOFF`) | ✅ | ✅ | `PWM = 0` immediately; `PWR_HOLD` (`G23`) HIGH & Power LED (`G22`) ON; HILT verifies boot-to-latch latency `< 1.0 s` |
| `PWR-02` | Low-battery boot rejection (`Vbat < V_CUTOFF`) | ✅ | ✅ | `PWR_HOLD` (`G23`) never asserts HIGH; `PWM = 0` |
| `PWR-03` | Boot button release gating | ✅ | ✅ | Holding `G21` LOW through boot does not trigger power-off; power-off arms only after `G21` releases |
| `PWR-04` | Short tap on `G21` during run (`< hold threshold`) | ✅ | — | Ignored (no accidental shutoff) |
| `PWR-05` | User power-off hold on `G21` (`>= hold threshold`) | ✅ | ✅ | `PWM = 0` → LEDs OFF → `PWR_HOLD` (`G23`) LOW |
| `PWR-06` | User power-off while motor is actively running | ✅ | ✅ | Motor stops (`PWM = 0`) before or simultaneously with `PWR_HOLD` drop |

### 3.2 Low-Battery Runtime Monitoring & Sag Immunity (`G33`, `G23`, `G26`)

| ID | Test Case | Host Unit (CI) | HILT Bench | Pass Criteria |
| :--- | :--- | :---: | :---: | :--- |
| `BAT-01` | Brief voltage sag (`< 2–3 s` below `V_CUTOFF`) | ✅ | ✅ | Debounce timer resets on recovery; `PWR_HOLD` stays HIGH, motor unaffected |
| `BAT-02` | Repeated intermittent sags (each `< debounce`) | ✅ | — | Does not accumulate into a false shutdown |
| `BAT-03` | Sustained low-`Vbat` (`>= debounce` below `V_CUTOFF`) | ✅ | ✅ | Immediate `PWM = 0` → LEDs OFF → `PWR_HOLD` (`G23`) LOW |
| `BAT-04` | Threshold boundary sweep (`V_CUTOFF ± 20 mV`) | ✅ | ✅ | HILT sweeps `G25` DAC1 across real `G33` ADC1 calibration curve to verify cutoff accuracy |

### 3.3 Motor Control, 8 Speed Presets & Failsafes (`G26`, `G32`, BLE HID)

| ID | Test Case | Host Unit (CI) | HILT Bench | Pass Criteria |
| :--- | :--- | :---: | :---: | :--- |
| `MOT-01` | Momentary Forward (`0x00E9` press/release) | ✅ | ✅ | `DIR = HIGH`, `PWM = active preset` while held; `PWM = 0` immediately on `0x0000` release |
| `MOT-02` | Momentary Reverse (`0x00EA` press/release) | ✅ | ✅ | `DIR = LOW`, `PWM = active preset` while held; `PWM = 0` immediately on release |
| `MOT-03` | Step up/down across all 8 presets (`0x00B5` / `0x00B6`) | ✅ | ✅ | Clamps at index `0` and `7`; HILT RMT measures all 8 LEDC duty cycles (`±2%`) and PWM frequency |
| `MOT-04` | Simultaneous `Vol+` + `Vol-` press | ✅ | ✅ | Immediate `PWM = 0` failsafe |
| `MOT-05` | Sudden BLE disconnect while motor is running | ✅ | ✅ | HILT drops NimBLE link mid-run; `PWM` drops to `0%` within `< 150 ms` |
| `MOT-06` | Unmapped keycode (`0x00CD` Play/Pause, invalid report) | ✅ | — | Ignored cleanly; no state corruption |

### 3.4 `2.0 s` Directional Reversal Dead-Time (`G26`, `G32`)

| ID | Test Case | Host Unit (CI) | HILT Bench | Pass Criteria |
| :--- | :--- | :---: | :---: | :--- |
| `REV-01` | `FWD` → stop → `REV` at `t < 2000 ms` (`500 ms`, `1999 ms`) | ✅ | ✅ | Blocked (`PWM = 0`) until full `2000 ms` elapses |
| `REV-02` | `FWD` → stop → hold `REV` across `2000 ms` boundary | ✅ | ✅ | *(TBD: auto-start at `t >= 2000 ms` vs. require release-and-repress)* |
| `REV-03` | `REV` → stop → `FWD` within `2000 ms` (symmetric) | ✅ | ✅ | Blocked for full `2000 ms` in reverse-to-forward direction |
| `REV-04` | Same-direction re-engage (`FWD` → stop → `FWD` at `100 ms`) | ✅ | ✅ | Allowed immediately without `2.0 s` lockout |
| `REV-05` | Zero `DIR` glitch while `PWM > 0` | ✅ | ✅ | HILT continuously watches `G32` vs. `G26` — `DIR` must never toggle while `PWM > 0` |

### 3.5 Bluetooth Pairing, Bonding & Status LED (`G25`, `G19`, NimBLE)

| ID | Test Case | Host Unit (CI) | HILT Bench | Pass Criteria |
| :--- | :--- | :---: | :---: | :--- |
| `BLE-01` | Boot with existing bond → auto-reconnect | ✅ | ✅ | `G19` flashes `1.5 Hz` while scanning, goes solid ON when HILT advertises & connects |
| `BLE-02` | Short press `G25` (`< 3 s`) | ✅ | ✅ | Restarts bonded reconnect (`1.5 Hz`); enters open pairing if no bond exists |
| `BLE-03` | Long press `G25` (`3–5 s`) | ✅ | ✅ | Clears saved NVS bonds, enters open pairing (`6 Hz`), bonds fresh with HILT |
| `BLE-04` | Scan timeout → Idle | ✅ | ✅ | `G19` turns OFF when no remote advertises |
| `BLE-05` | Real NimBLE encrypted HID round-trip & reboot persistence | — | ✅ | HILT-only: verifies `0x1812` GATT service, `reportId = 3`, and bond persistence across DUT reboot |
