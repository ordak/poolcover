# M5Atom Lite Motor Controller — Interface Specification

**Target Hardware:** M5Stack M5Atom Lite (`ESP32-PICO-D4`)  
**Supply Input:** `5V` regulated (via USB-C or bottom `5V` rail; internal `5V → 3.3V` regulator supplies `3.3V`)  
**GPIO Logic Level:** `3.3V` (inputs are **not** 5V-tolerant; max ~12–20 mA per output pin)

---

## 1. Physical Pinout & Allocation

### Top-Down Protoboard View
*(LED/button facing up, USB-C at top, Grove port at bottom. Always verify against the silkscreen/sticker on the back of the M5Atom before applying power.)*

```text
                [ USB-C ]
           ┌─────────────────┐
  G21  ─── │ o             o │ ─── 3V3   (unused output rail)
  G25  ─── │ o             o │ ─── G22   (Power LED)
   5V  ─── │ o  (RGB / BTN)o │ ─── G19   (Bluetooth LED)
  GND  ─── │ o             o │ ─── G23   (PWR_HOLD latch)
           │               o │ ─── G33   (Vbat ADC1 sense)
           └────[ Grove ]────┘
         (4-pin)         (5-pin)

  Grove (HY2.0-4P):
    Black  = GND
    Red    = 5V  (leave n/c unless motor driver needs 5V logic ref)
    Yellow = G26 (Motor PWM)
    White  = G32 (Motor DIR)
```

### Complete GPIO Allocation Table
All **8 external GPIOs** are allocated (0 spares remaining). None of the chosen pins are ESP32 boot-strapping pins.

| Signal | Pin | Location | Direction | Electrical / Circuit Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Motor PWM** | `GPIO 26` | Grove (Yellow) | Output (LEDC PWM) | `3.3V` PWM signal to motor driver |
| **Motor DIR** | `GPIO 32` | Grove (White) | Output (Digital) | `3.3V` direction (`HIGH` = Fwd, `LOW` = Rev; polarity configurable) |
| **Power Button** | `GPIO 21` | Bottom 4-pin | Input (`INPUT_PULLUP`) | Momentary pushbutton to `GND` (active LOW); also triggers boot hold-up circuit |
| **BT Pair Button** | `GPIO 25` | Bottom 4-pin | Input (`INPUT_PULLUP`) | Momentary pushbutton to `GND` (active LOW) |
| **Power LED** | `GPIO 22` | Bottom 5-pin | Output (Digital) | `3.3V` → `220–330 Ω` series resistor → LED → `GND` |
| **Bluetooth LED** | `GPIO 19` | Bottom 5-pin | Output (Digital) | `3.3V` → `220–330 Ω` series resistor → LED → `GND` |
| **Power Latch (`PWR_HOLD`)** | `GPIO 23` | Bottom 5-pin | Output (Digital) | `HIGH` = latch external power FET ON; `LOW` = cut system power |
| **Battery Sense (`Vbat`)** | `GPIO 33` | Bottom 5-pin | Input (Analog `ADC1_CH5`) | Resistor voltage divider (`≤ 3.0V` at max `Vbat`) + `0.1 µF` filter cap to `GND` |
| *(Built-in RGB LED)* | `GPIO 27` | On-board | Output (SK6812) | Optional diagnostic / speed-step / direction indicator |
| *(Built-in Button)* | `GPIO 39` | On-board | Input (Active LOW) | Optional backup BT pairing button |

> **Power Safety Note:** Do not apply external `5V` to the `5V` header/Grove pin while USB-C is plugged in for flashing, unless an isolation diode/OR-ing circuit is present.

---

## 2. Power-On, Self-Latching & Low-Battery Cutoff

### Hardware Requirement (External Power Circuit)
- A momentary **short press (`< 1 s`)** of the Power Button flash-charges a hold-up RC capacitor that turns on a high-side power switch/FET long enough for the `5V` rail to energize and the M5Atom Lite to boot and sample `Vbat` (target hold-up window: `~1.0–1.5 s`).
- Once booted, the system remains powered **only** while the M5Atom asserts `GPIO 23` (`PWR_HOLD` = `HIGH`). Dropping `GPIO 23` `LOW` (or failing to assert it before the hold-up capacitor discharges) cuts power completely.

### Firmware Power State Behavior
1. **Boot Sequence:**
   - Immediately set `GPIO 26` (`PWM`) = `0` (motor off) and read `Vbat` on `GPIO 33` (`ADC1_CH5`, averaged over multiple samples).
   - If `Vbat >= V_CUTOFF`: assert `GPIO 23` (`PWR_HOLD` = `HIGH`) and turn on the **Power LED** (`GPIO 22` = `HIGH`).
   - If `Vbat < V_CUTOFF`: do **not** assert `PWR_HOLD` (leave `GPIO 23` `LOW`); optionally flash a brief low-battery warning on the Power/RGB LED before the hold-up cap decays and shuts the unit off.
2. **Runtime Low-Battery Auto Power-Off:**
   - Continuously monitor `Vbat` on `GPIO 33`.
   - If `Vbat` stays below `V_CUTOFF` continuously for a debounce period (default **2–3 seconds**, to prevent nuisance trips from motor startup voltage sag):
     1. Immediately command motor stop (`PWM = 0`).
     2. Turn off status LEDs.
     3. De-assert `GPIO 23` (`PWR_HOLD` = `LOW`) to cut system power.
3. **User Power-Off (`GPIO 21`):**
   - Wait for the initial boot button press to be released before arming power-off detection.
   - Pressing/holding the Power Button (`GPIO 21`) during normal operation (hold duration TBD, e.g., `1–2 s`) executes the same safe shutdown sequence (`PWM = 0` → LEDs off → `PWR_HOLD = LOW`).

---

## 3. Motor Control Interface (`GPIO 26` PWM, `GPIO 32` DIR)

### Preset Speed Steps (8 Levels)
- The controller maintains an index `0..7` into an 8-entry preset PWM duty-cycle table (default placeholder values, tunable):
  - Step 1–8: `15%, 25%, 38%, 50%, 62%, 75%, 88%, 100%` *(TBD)*
- **BT `Fwd` (Next Track, `0x00B5`):** Step preset index **up** by 1 (clamped at max step `7`).
- **BT `Rev` (Prev Track, `0x00B6`):** Step preset index **down** by 1 (clamped at min step `0`).

### Momentary Motor Operation
- **Hold BT `Vol+` (`0x00E9`):** Drive motor **Forward** (`DIR = HIGH`, `PWM` = active preset duty cycle).
- **Hold BT `Vol-` (`0x00EA`):** Drive motor **Reverse** (`DIR = LOW`, `PWM` = active preset duty cycle).
- **Release / Simultaneous Press / BLE Disconnect:** Immediately command **`PWM = 0`** (hard stop). Motor must **never** remain energized if Bluetooth disconnects or both directions are asserted simultaneously.

### Directional Reversal Dead-Time (Hardcoded Safety Lockout)
- **Requirement:** Enforce a **hardcoded `2.0 s` (`2000 ms`) dead time** between Forward and Reverse motor operation.
- **Behavior:**
  - Whenever the motor stops after running in direction `D` (`FWD` or `REV`), record `lastStopMs` and `lastDirection = D`.
  - If the operator commands the **opposite** direction (`!D`) while `(millis() - lastStopMs) < 2000`, the controller **blocks** motor output (`PWM = 0`) until the full `2000 ms` dead-time window has elapsed.
  - Re-engaging the **same** direction (`D`) is permitted immediately without waiting for the 2-second lockout.
  - `DIR` (`GPIO 32`) should only be switched while `PWM == 0`.

---

## 4. Bluetooth Control & Status (`GPIO 25` Button, `GPIO 19` LED)

### Supported Remote Profile
- **Protocol:** BLE HID over GATT (`0x1812`), Consumer Control (Usage Page `0x0C`), encrypted/bonded link via NimBLE.
- **Verified Keycodes (Recoil PRC-1, `reportId = 3`, 16-bit LE usage array):**
  - `0x00E9` (`Vol+`) — Momentary Forward (reports press & release)
  - `0x00EA` (`Vol-`) — Momentary Reverse (reports press & release)
  - `0x00B5` (`Next / Fwd`) — Step PWM preset up (one-shot pulse)
  - `0x00B6` (`Prev / Rev`) — Step PWM preset down (one-shot pulse)
  - `0x00CD` (`Play/Pause`) — Reserved / optional auxiliary function
  - `0x0000` — Button released

### Bluetooth Pairing Button (`GPIO 25`, Active LOW)
- **Short Press (`< 3 s`):** Restart scan/reconnect for the **remembered (bonded)** BLE device (if a bond exists; otherwise enter pairing mode).
- **Long Press (`3–5 s`):** Delete all saved BLE bonds and enter **open pairing mode** (close-range RSSI filter to avoid pairing distant devices).
- **Boot Behavior:** If a bonded device exists, automatically start searching for the remembered device on boot.

### Bluetooth Status LED (`GPIO 19`)
| BLE State | LED Behavior | Timing |
| :--- | :--- | :--- |
| **Connected** | **Solid ON** | Continuous `HIGH` |
| **Pairing Mode** (open scan for new device) | **Fast Flash (`6 Hz`)** | `~83 ms` ON / `~83 ms` OFF (`167 ms` period) |
| **Reconnecting** (searching for remembered device) | **Slow Flash (`1.5 Hz`)** | `~333 ms` ON / `~333 ms` OFF (`667 ms` period) |
| **Idle / Scan Timed Out** | **OFF** | Continuous `LOW` |

---

## 5. Power LED (`GPIO 22`) & Built-In RGB LED (`GPIO 27`)
- **Power LED (`GPIO 22`):** Solid ON whenever the system is latched powered on (`PWR_HOLD = HIGH`). *(Optional: blink rapidly during low-battery warning just prior to auto-shutoff.)*
- **Built-In RGB LED (`GPIO 27`):** Optional on-board diagnostic indicator (e.g., show current speed step color + 2 Hz Green/Red blink overlay while Forward/Reverse is active, or yellow/orange while held in the 2 s reversal dead-time lockout).

---

## 6. Open Parameters (To Finalize Before Implementation)
- [ ] **Battery pack chemistry & nominal/cutoff voltages** (`V_MAX`, `V_CUTOFF`) and exact voltage divider resistors (`R_TOP`, `R_BOT`)
- [ ] **Motor driver model & PWM frequency** (e.g., `20 kHz` vs `1 kHz`) and `DIR` polarity (`HIGH` = Fwd vs `LOW` = Fwd)
- [ ] **Final 8 PWM duty-cycle preset values** (and whether soft-start ramping is desired)
- [ ] **Power button (`G21`) shutdown press duration** (short tap vs. `1–2 s` hold to prevent accidental shutoff)
- [ ] **Hold-up RC / FET power latch schematic** (verify boot-to-`PWR_HOLD` latency; ESP32 Arduino boot is typically `~200–350 ms`)
