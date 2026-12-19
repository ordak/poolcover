#include <Arduino.h>
#include <FastLED.h>
#include <NimBLEDevice.h>
#include <map>
#include <vector>

// M5Atom Lite pins
constexpr uint8_t LED_PIN = 27;
constexpr uint8_t BTN_PIN = 39;  // Active LOW (external pull-up)
constexpr uint8_t NUM_LEDS = 1;
constexpr uint8_t LED_BRIGHTNESS = 45;

// Timing
constexpr uint32_t DEBOUNCE_MS = 30;
constexpr uint32_t LONG_PRESS_MS = 3000;
constexpr uint32_t SCAN_DURATION_MS = 30000;
constexpr uint32_t SCROLL_STEP_MS = 80;
constexpr uint32_t BLINK_PERIOD_MS = 500;  // 2 Hz
constexpr uint32_t BLINK_ON_MS = 125;      // 25% duty cycle

// BLE HID UUIDs
static const NimBLEUUID HID_SERVICE_UUID((uint16_t)0x1812);
static const NimBLEUUID HID_REPORT_MAP_UUID((uint16_t)0x2A4B);
static const NimBLEUUID HID_REPORT_CHAR_UUID((uint16_t)0x2A4D);
static const NimBLEUUID HID_BOOT_MOUSE_UUID((uint16_t)0x2A33);
static const NimBLEUUID HID_REPORT_REF_DESC_UUID((uint16_t)0x2908);
static const NimBLEUUID HID_PROTOCOL_MODE_UUID((uint16_t)0x2A4E);

// Standard HID Consumer Control (Usage Page 0x0C) Usage IDs
constexpr uint16_t USAGE_SCAN_NEXT_TRACK = 0x00B5;
constexpr uint16_t USAGE_SCAN_PREV_TRACK = 0x00B6;
constexpr uint16_t USAGE_PLAY_PAUSE      = 0x00CD;
constexpr uint16_t USAGE_VOLUME_UP       = 0x00E9;
constexpr uint16_t USAGE_VOLUME_DOWN     = 0x00EA;

CRGB leds[NUM_LEDS];

struct ColorEntry {
    const char* name;
    CRGB color;
};

constexpr ColorEntry COLORS[] = {
    {"Red", CRGB::Red},
    {"Orange", CRGB::Orange},
    {"Yellow", CRGB::Yellow},
    {"Green", CRGB::Green},
    {"Cyan", CRGB::Cyan},
    {"Blue", CRGB::Blue},
    {"Magenta", CRGB::Magenta},
    {"White", CRGB::White},
    {"Off", CRGB::Black},
};
constexpr size_t NUM_COLORS = sizeof(COLORS) / sizeof(COLORS[0]);

enum class AppState {
    IDLE,
    SCANNING,
    CONNECTING,
    CONNECTED,
};

struct WheelField {
    bool found = false;
    uint8_t reportId = 0;
    uint16_t bitOffset = 0;
    uint8_t bitSize = 8;
};

struct ConsumerBitField {
    uint8_t reportId = 0;
    uint16_t bitOffset = 0;
    uint16_t usage = 0;
};

struct ConsumerArrayField {
    bool found = false;
    uint8_t reportId = 0;
    uint16_t bitOffset = 0;
    uint8_t bitSize = 16;
    uint8_t count = 1;
};

struct ParsedReportMap {
    bool hasMouse = false;
    uint8_t mouseReportId = 0;
    WheelField wheel;

    bool hasConsumer = false;
    uint8_t consumerReportId = 0;
    std::vector<ConsumerBitField> consumerBits;
    ConsumerArrayField consumerArray;
};

volatile AppState appState = AppState::IDLE;
volatile int colorDelta = 0;
volatile bool toggleLedRequested = false;
volatile bool nextHeld = false;
volatile bool prevHeld = false;
volatile uint32_t holdStartMs = 0;

size_t colorIndex = 0;
bool ledEnabled = true;
uint8_t prevButtons = 0;
uint32_t prevConsumerMask = 0;
uint16_t prevConsumerUsage = 0;
uint32_t lastScrollStepMs = 0;

static ParsedReportMap parsedMap;
static std::map<uint16_t, uint8_t> handleToReportId;

static const NimBLEAdvertisedDevice* targetDevice = nullptr;
static NimBLEClient* pClient = nullptr;
static bool pendingConnect = false;
static bool scanReconnectOnly = false;

// Button debounce / long-press tracking
bool lastRawBtn = HIGH;
bool stableBtn = HIGH;
uint32_t lastBtnChangeMs = 0;
uint32_t btnPressedAtMs = 0;
bool longPressHandled = false;

void setLed(CRGB color) {
    leds[0] = color;
    FastLED.show();
}

void applyColor(size_t idx) {
    if (!ledEnabled) {
        setLed(CRGB::Black);
        Serial.println("LED -> Off (toggled)");
        return;
    }
    setLed(COLORS[idx].color);
    Serial.printf("LED -> %s\n", COLORS[idx].name);
}

// Parse USB HID Report Map (0x2A4B) for both Mouse (Wheel) and Consumer Control (Media buttons)
ParsedReportMap parseReportMap(const uint8_t* data, size_t len) {
    ParsedReportMap result;
    uint32_t usagePage = 0;
    uint32_t reportSize = 0;
    uint32_t reportCount = 0;
    uint8_t reportId = 0;
    std::map<uint8_t, uint16_t> bitOffsets;

    std::vector<uint32_t> usages;
    uint32_t usageMin = 0;
    uint32_t usageMax = 0;
    bool hasUsageRange = false;

    size_t i = 0;
    while (i < len) {
        uint8_t b = data[i++];
        if (b == 0xFE) {
            if (i + 1 >= len) break;
            uint8_t dataSize = data[i];
            i += 2 + dataSize;
            continue;
        }

        uint8_t sizeCode = b & 0x03;
        uint8_t itemSize = (sizeCode == 3) ? 4 : sizeCode;
        uint8_t itemType = (b >> 2) & 0x03;
        uint8_t itemTag = (b >> 4) & 0x0F;

        if (i + itemSize > len) break;

        uint32_t val = 0;
        for (uint8_t k = 0; k < itemSize; ++k) {
            val |= ((uint32_t)data[i + k]) << (8 * k);
        }
        i += itemSize;

        if (itemType == 1) {  // Global
            if (itemTag == 0) usagePage = val;
            else if (itemTag == 7) reportSize = val;
            else if (itemTag == 8) reportId = (uint8_t)val;
            else if (itemTag == 9) reportCount = val;
        } else if (itemType == 2) {  // Local
            if (itemTag == 0) usages.push_back(val);
            else if (itemTag == 1) {
                usageMin = val;
                hasUsageRange = true;
            } else if (itemTag == 2) {
                usageMax = val;
                hasUsageRange = true;
            }
        } else if (itemType == 0) {  // Main
            if (itemTag == 8) {      // Input
                bool isConstant = (val & 0x01) != 0;
                bool isVariable = (val & 0x02) != 0;  // 0 = Array, 1 = Variable
                uint16_t& curOffset = bitOffsets[reportId];

                if (!isConstant && usagePage == 0x01) {  // Generic Desktop
                    for (uint32_t idx = 0; idx < reportCount; ++idx) {
                        uint32_t u = 0;
                        if (!usages.empty()) {
                            u = (idx < usages.size()) ? usages[idx] : usages.back();
                        } else if (hasUsageRange) {
                            u = usageMin + idx;
                            if (u > usageMax) u = usageMax;
                        }
                        if (u == 0x30 || u == 0x31) {  // X / Y
                            result.hasMouse = true;
                            result.mouseReportId = reportId;
                        }
                        if (u == 0x38 && !result.wheel.found) {  // Wheel
                            result.hasMouse = true;
                            result.mouseReportId = reportId;
                            result.wheel.found = true;
                            result.wheel.reportId = reportId;
                            result.wheel.bitOffset = curOffset + idx * reportSize;
                            result.wheel.bitSize = (uint8_t)reportSize;
                        }
                    }
                } else if (!isConstant && usagePage == 0x0C) {  // Consumer Control
                    result.hasConsumer = true;
                    result.consumerReportId = reportId;
                    if (isVariable && reportSize == 1) {
                        // Bitfield of individual Consumer usages
                        for (uint32_t idx = 0; idx < reportCount; ++idx) {
                            uint32_t u = 0;
                            if (!usages.empty()) {
                                u = (idx < usages.size()) ? usages[idx] : usages.back();
                            } else if (hasUsageRange) {
                                u = usageMin + idx;
                                if (u > usageMax) u = usageMax;
                            }
                            if (u != 0) {
                                ConsumerBitField bf;
                                bf.reportId = reportId;
                                bf.bitOffset = curOffset + idx;
                                bf.usage = (uint16_t)u;
                                result.consumerBits.push_back(bf);
                            }
                        }
                    } else if (!isVariable && !result.consumerArray.found) {
                        // Array of 8-bit or 16-bit Consumer usage codes
                        result.consumerArray.found = true;
                        result.consumerArray.reportId = reportId;
                        result.consumerArray.bitOffset = curOffset;
                        result.consumerArray.bitSize = (uint8_t)reportSize;
                        result.consumerArray.count = (uint8_t)reportCount;
                    }
                }

                curOffset += (uint16_t)(reportSize * reportCount);
            }

            usages.clear();
            usageMin = 0;
            usageMax = 0;
            hasUsageRange = false;
        }
    }

    return result;
}

uint32_t extractUnsignedBits(const uint8_t* data, size_t len, uint16_t bitOffset, uint8_t bitSize) {
    if (bitSize == 0 || bitSize > 32) return 0;
    if ((uint32_t)bitOffset + bitSize > len * 8) return 0;

    uint32_t raw = 0;
    for (uint8_t b = 0; b < bitSize; ++b) {
        uint16_t pos = bitOffset + b;
        if ((data[pos / 8] >> (pos % 8)) & 0x01) {
            raw |= (1UL << b);
        }
    }
    return raw;
}

int32_t extractSignedBits(const uint8_t* data, size_t len, uint16_t bitOffset, uint8_t bitSize) {
    uint32_t raw = extractUnsignedBits(data, len, bitOffset, bitSize);
    if (bitSize > 0 && bitSize < 32) {
        uint32_t signBit = 1UL << (bitSize - 1);
        if (raw & signBit) {
            raw |= (~0UL << bitSize);
        }
    }
    return (int32_t)raw;
}

void handleConsumerUsage(uint16_t usage) {
    switch (usage) {
        case USAGE_SCAN_NEXT_TRACK:
            Serial.println("[MEDIA] Next Track (0x00B5) -> next color");
            ledEnabled = true;
            colorDelta += 1;
            break;
        case USAGE_VOLUME_UP:
            Serial.println("[MEDIA] Volume Up (0x00E9) held -> blinking Green");
            break;
        case USAGE_SCAN_PREV_TRACK:
            Serial.println("[MEDIA] Prev Track (0x00B6) -> prev color");
            ledEnabled = true;
            colorDelta -= 1;
            break;
        case USAGE_VOLUME_DOWN:
            Serial.println("[MEDIA] Volume Down (0x00EA) held -> blinking Red");
            break;
        case USAGE_PLAY_PAUSE:
            Serial.println("[MEDIA] Play/Pause (0x00CD) -> toggle LED");
            toggleLedRequested = true;
            break;
        default:
            Serial.printf("[MEDIA] Other Consumer usage: 0x%04X\n", usage);
            break;
    }
}

void updateHeldButtons(bool greenNow, bool redNow) {
    if ((greenNow && !nextHeld) || (redNow && !prevHeld)) {
        holdStartMs = millis();  // Start blink cycle immediately on press
    }
    if (!greenNow && nextHeld) {
        Serial.println("[MEDIA] Volume Up released");
    }
    if (!redNow && prevHeld) {
        Serial.println("[MEDIA] Volume Down released");
    }
    nextHeld = greenNow;
    prevHeld = redNow;
}

void startScan(const char* reason, bool reconnectOnly = false) {
    if (pClient && pClient->isConnected()) {
        pClient->disconnect();
    }
    targetDevice = nullptr;
    pendingConnect = false;
    scanReconnectOnly = reconnectOnly;

    NimBLEScan* pScan = NimBLEDevice::getScan();
    if (pScan->isScanning()) {
        pScan->stop();
    }

    Serial.printf("\n[BLE] Starting scan (%s, %s) for %lus...\n",
                  reason,
                  reconnectOnly ? "bonded-only" : "pairing mode",
                  SCAN_DURATION_MS / 1000UL);
    if (!reconnectOnly) {
        Serial.println("[BLE] Put your BLE remote/mouse in pairing mode (hold close to M5Atom).");
    }
    appState = AppState::SCANNING;
    pScan->start(SCAN_DURATION_MS, false);
}

void hidNotifyCallback(NimBLERemoteCharacteristic* pChar, uint8_t* pData, size_t length, bool isNotify) {
    if (length < 1) {
        return;
    }

    uint8_t reportId = 0;
    auto it = handleToReportId.find(pChar->getHandle());
    if (it != handleToReportId.end()) {
        reportId = it->second;
    }

    // Check whether this notification matches our parsed Consumer array/bitfield or Mouse report
    bool isConsumerArray = parsedMap.consumerArray.found &&
                           (parsedMap.consumerArray.reportId == 0 || reportId == parsedMap.consumerArray.reportId);
    bool isConsumerBits = !parsedMap.consumerBits.empty() &&
                          (parsedMap.consumerBits[0].reportId == 0 || reportId == parsedMap.consumerBits[0].reportId);
    bool isConsumerReport = isConsumerArray || isConsumerBits;
    bool isMouseReport = parsedMap.hasMouse &&
                         (parsedMap.mouseReportId == 0 || reportId == parsedMap.mouseReportId);

    if (!isMouseReport) {
        Serial.printf("[HID id=%u len=%u] raw:", reportId, (unsigned)length);
        for (size_t i = 0; i < length; ++i) {
            Serial.printf(" %02X", pData[i]);
        }
        Serial.println();
    }

    if (isConsumerReport) {
        if (isConsumerBits) {
            uint32_t curMask = 0;
            bool nextNow = false;
            bool prevNow = false;
            for (size_t i = 0; i < parsedMap.consumerBits.size() && i < 32; ++i) {
                const auto& bf = parsedMap.consumerBits[i];
                if (bf.reportId != reportId && bf.reportId != 0) continue;
                if (extractUnsignedBits(pData, length, bf.bitOffset, 1) != 0) {
                    curMask |= (1UL << i);
                    if (bf.usage == USAGE_VOLUME_UP) nextNow = true;
                    if (bf.usage == USAGE_VOLUME_DOWN) prevNow = true;
                }
            }
            uint32_t newlyPressed = curMask & ~prevConsumerMask;
            prevConsumerMask = curMask;
            updateHeldButtons(nextNow, prevNow);

            for (size_t i = 0; i < parsedMap.consumerBits.size() && i < 32; ++i) {
                if (newlyPressed & (1UL << i)) {
                    handleConsumerUsage(parsedMap.consumerBits[i].usage);
                }
            }
        } else if (isConsumerArray) {
            uint16_t usage = (uint16_t)extractUnsignedBits(
                pData, length, parsedMap.consumerArray.bitOffset, parsedMap.consumerArray.bitSize);
            updateHeldButtons(usage == USAGE_VOLUME_UP, usage == USAGE_VOLUME_DOWN);
            if (usage != 0 && usage != prevConsumerUsage) {
                handleConsumerUsage(usage);
            }
            prevConsumerUsage = usage;
        }
        return;
    }

    if (isMouseReport || (!parsedMap.hasConsumer && !parsedMap.hasMouse)) {
        uint8_t buttons = pData[0];
        uint8_t newlyPressed = buttons & ~prevButtons;
        if (buttons != prevButtons) {
            Serial.printf("[HID id=%u len=%u] raw:", reportId, (unsigned)length);
            for (size_t i = 0; i < length; ++i) {
                Serial.printf(" %02X", pData[i]);
            }
            Serial.println();
        }
        prevButtons = buttons;

        int32_t wheel = 0;
        if (parsedMap.wheel.found) {
            wheel = extractSignedBits(pData, length, parsedMap.wheel.bitOffset, parsedMap.wheel.bitSize);
        } else if (length == 4) {
            wheel = (int8_t)pData[3];
        } else if (length >= 6) {
            wheel = (int8_t)pData[5];
        }

        if (newlyPressed & 0x01) {
            Serial.println("[MOUSE] Left click -> next color");
            ledEnabled = true;
            colorDelta += 1;
        }
        if (newlyPressed & 0x02) {
            Serial.println("[MOUSE] Right click -> prev color");
            ledEnabled = true;
            colorDelta -= 1;
        }

        if (wheel != 0) {
            uint32_t now = millis();
            if (now - lastScrollStepMs >= SCROLL_STEP_MS) {
                lastScrollStepMs = now;
                ledEnabled = true;
                if (wheel > 0) {
                    Serial.printf("[MOUSE] Scroll up (%ld) -> next color\n", (long)wheel);
                    colorDelta += 1;
                } else {
                    Serial.printf("[MOUSE] Scroll down (%ld) -> prev color\n", (long)wheel);
                    colorDelta -= 1;
                }
            }
        }
    }
}

class ClientCallbacks : public NimBLEClientCallbacks {
    void onConnect(NimBLEClient* client) override {
        Serial.printf("[BLE] Connected to %s\n", client->getPeerAddress().toString().c_str());
    }

    void onDisconnect(NimBLEClient* client, int reason) override {
        Serial.printf("[BLE] Disconnected (reason=%d)\n", reason);
        prevButtons = 0;
        prevConsumerMask = 0;
        prevConsumerUsage = 0;
        nextHeld = false;
        prevHeld = false;
        appState = AppState::IDLE;
    }

    void onAuthenticationComplete(NimBLEConnInfo& connInfo) override {
        Serial.printf("[BLE] Auth complete: encrypted=%d bonded=%d\n",
                      connInfo.isEncrypted(), connInfo.isBonded());
    }
};

class ScanCallbacks : public NimBLEScanCallbacks {
    void onResult(const NimBLEAdvertisedDevice* adv) override {
        bool isBonded = NimBLEDevice::isBonded(adv->getAddress());
        bool isHid = adv->isAdvertisingService(HID_SERVICE_UUID);
        uint16_t appearance = adv->haveAppearance() ? adv->getAppearance() : 0;
        bool isHidAppearance = (appearance >= 0x03C0 && appearance <= 0x03C4);

        if (scanReconnectOnly) {
            if (!isBonded) {
                return;
            }
            Serial.printf("[BLE] Found bonded device: name='%s' addr=%s rssi=%d\n",
                          adv->getName().c_str(),
                          adv->getAddress().toString().c_str(),
                          adv->getRSSI());
            NimBLEDevice::getScan()->stop();
            targetDevice = adv;
            pendingConnect = true;
            return;
        }

        // Pairing mode: require close range so distant devices don't hijack pairing
        if (adv->getRSSI() < -80) {
            return;
        }

        std::string name = adv->getName();
        bool isTargetName = (name.find("PRC-1") != std::string::npos ||
                             name.find("BT-005") != std::string::npos);

        if (!isHid && !isHidAppearance && !isTargetName) {
            if (!name.empty()) {
                Serial.printf("[BLE] Nearby (non-HID): name='%s' addr=%s rssi=%d app=0x%04X\n",
                              name.c_str(),
                              adv->getAddress().toString().c_str(),
                              adv->getRSSI(),
                              appearance);
            }
            return;
        }

        Serial.printf("[BLE] Found target/HID device: name='%s' addr=%s rssi=%d appearance=0x%04X\n",
                      name.c_str(),
                      adv->getAddress().toString().c_str(),
                      adv->getRSSI(),
                      appearance);

        NimBLEDevice::getScan()->stop();
        targetDevice = adv;
        pendingConnect = true;
    }

    void onScanEnd(const NimBLEScanResults& results, int reason) override {
        if (appState == AppState::SCANNING && !pendingConnect) {
            Serial.println("[BLE] Scan ended without finding an HID device. Press button to scan again.");
            appState = AppState::IDLE;
        }
    }
};

static ClientCallbacks clientCallbacks;
static ScanCallbacks scanCallbacks;

bool connectToDevice(const NimBLEAdvertisedDevice* adv) {
    appState = AppState::CONNECTING;
    parsedMap = ParsedReportMap{};
    handleToReportId.clear();

    Serial.printf("[BLE] Connecting to '%s' (%s)...\n",
                  adv->getName().c_str(), adv->getAddress().toString().c_str());

    if (!pClient) {
        pClient = NimBLEDevice::createClient();
        pClient->setClientCallbacks(&clientCallbacks, false);
        pClient->setConnectionParams(6, 12, 0, 200);
        pClient->setConnectTimeout(4 * 1000);
    }

    if (!pClient->connect(adv)) {
        Serial.println("[BLE] Connection failed.");
        return false;
    }

    Serial.println("[BLE] Securing connection (bonding)...");
    if (!pClient->secureConnection()) {
        Serial.println("[BLE] Warning: secureConnection() returned false; continuing anyway...");
    }

    NimBLERemoteService* pHidSvc = pClient->getService(HID_SERVICE_UUID);
    if (!pHidSvc) {
        Serial.println("[BLE] HID service (0x1812) not found!");
        pClient->disconnect();
        return false;
    }

    NimBLERemoteCharacteristic* pReportMap = pHidSvc->getCharacteristic(HID_REPORT_MAP_UUID);
    if (pReportMap && pReportMap->canRead()) {
        std::string mapData = pReportMap->readValue();
        if (!mapData.empty()) {
            parsedMap = parseReportMap(
                reinterpret_cast<const uint8_t*>(mapData.data()), mapData.size());
            Serial.printf("[HID] Report Map (%u bytes): hasMouse=%d hasConsumer=%d\n",
                          (unsigned)mapData.size(), parsedMap.hasMouse, parsedMap.hasConsumer);
            if (parsedMap.wheel.found) {
                Serial.printf("[HID]   Wheel: reportId=%u bitOffset=%u bitSize=%u\n",
                              parsedMap.wheel.reportId, parsedMap.wheel.bitOffset, parsedMap.wheel.bitSize);
            }
            if (!parsedMap.consumerBits.empty()) {
                Serial.printf("[HID]   Consumer bitfield (%u bits, reportId=%u):",
                              (unsigned)parsedMap.consumerBits.size(), parsedMap.consumerReportId);
                for (const auto& bf : parsedMap.consumerBits) {
                    Serial.printf(" [bit%u=0x%04X]", bf.bitOffset, bf.usage);
                }
                Serial.println();
            }
            if (parsedMap.consumerArray.found) {
                Serial.printf("[HID]   Consumer array: reportId=%u bitOffset=%u bitSize=%u count=%u\n",
                              parsedMap.consumerArray.reportId,
                              parsedMap.consumerArray.bitOffset,
                              parsedMap.consumerArray.bitSize,
                              parsedMap.consumerArray.count);
            }
        }
    }

    NimBLERemoteCharacteristic* pProtoMode = pHidSvc->getCharacteristic(HID_PROTOCOL_MODE_UUID);
    if (pProtoMode && pProtoMode->canWriteNoResponse()) {
        uint8_t reportMode = 0x01;
        pProtoMode->writeValue(&reportMode, 1, false);
    }

    int subscribedCount = 0;
    const auto& chars = pHidSvc->getCharacteristics(true);
    for (auto* pChar : chars) {
        NimBLEUUID uuid = pChar->getUUID();
        if ((uuid == HID_REPORT_CHAR_UUID || uuid == HID_BOOT_MOUSE_UUID) && pChar->canNotify()) {
            uint8_t reportId = 0;
            uint8_t reportType = 0;
            NimBLERemoteDescriptor* pRefDesc = pChar->getDescriptor(HID_REPORT_REF_DESC_UUID);
            if (pRefDesc) {
                std::string val = pRefDesc->readValue();
                if (val.size() >= 2) {
                    reportId = (uint8_t)val[0];
                    reportType = (uint8_t)val[1];
                }
            }

            if (reportType == 0 || reportType == 1) {
                handleToReportId[pChar->getHandle()] = reportId;
                if (pChar->subscribe(true, hidNotifyCallback)) {
                    subscribedCount++;
                    Serial.printf("[BLE] Subscribed to %s (handle=0x%04X, reportId=%u, type=%u)\n",
                                  uuid.toString().c_str(), pChar->getHandle(), reportId, reportType);
                } else {
                    Serial.printf("[BLE] Failed to subscribe to handle=0x%04X\n", pChar->getHandle());
                }
            }
        }
    }

    if (subscribedCount == 0) {
        Serial.println("[BLE] No HID input report characteristics subscribed!");
        pClient->disconnect();
        return false;
    }

    prevButtons = 0;
    prevConsumerMask = 0;
    prevConsumerUsage = 0;
    nextHeld = false;
    prevHeld = false;
    ledEnabled = true;
    appState = AppState::CONNECTED;
    Serial.printf("[BLE] Ready! Subscribed to %d HID report(s).\n", subscribedCount);
    applyColor(colorIndex);
    return true;
}

void handleButton() {
    bool raw = digitalRead(BTN_PIN);
    uint32_t now = millis();

    if (raw != lastRawBtn) {
        lastBtnChangeMs = now;
        lastRawBtn = raw;
    }

    if ((now - lastBtnChangeMs) >= DEBOUNCE_MS && raw != stableBtn) {
        stableBtn = raw;
        if (stableBtn == LOW) {
            btnPressedAtMs = now;
            longPressHandled = false;
        } else if (!longPressHandled) {
            startScan("button press");
        }
    }

    if (stableBtn == LOW && !longPressHandled && (now - btnPressedAtMs) >= LONG_PRESS_MS) {
        longPressHandled = true;
        Serial.println("\n[BLE] Long press -> deleting all saved bonds!");
        if (pClient && pClient->isConnected()) {
            pClient->disconnect();
        }
        NimBLEDevice::deleteAllBonds();
        setLed(CRGB::Purple);
        delay(300);
        startScan("fresh pairing after bond clear");
    }
}

void updateStatusLed() {
    uint32_t now = millis();
    switch (appState) {
        case AppState::IDLE:
            setLed(CRGB(16, 16, 16));
            break;
        case AppState::SCANNING:
            setLed(((now / 250) % 2 == 0) ? CRGB::Blue : CRGB::Black);
            break;
        case AppState::CONNECTING:
            setLed(((now / 100) % 2 == 0) ? CRGB::Cyan : CRGB::Black);
            break;
        case AppState::CONNECTED: {
            CRGB staticColor = ledEnabled ? COLORS[colorIndex].color : CRGB::Black;
            if (nextHeld || prevHeld) {
                uint32_t phase = (now - holdStartMs) % BLINK_PERIOD_MS;
                if (phase < BLINK_ON_MS) {
                    setLed(nextHeld ? CRGB::Green : CRGB::Red);
                } else {
                    setLed(staticColor);
                }
            } else {
                setLed(staticColor);
            }
            break;
        }
    }
}

void setup() {
    pinMode(BTN_PIN, INPUT);
    Serial.begin(115200);
    delay(300);

    FastLED.addLeds<SK6812, LED_PIN, GRB>(leds, NUM_LEDS);
    FastLED.setBrightness(LED_BRIGHTNESS);
    setLed(CRGB(16, 16, 16));

    Serial.println("\n=== M5Atom Lite BLE HID Controller (Mouse + Media Remote) ===");
    Serial.println("Short press button: Enter pairing/scan mode (blinking blue)");
    Serial.println("Hold button 3s:     Clear saved Bluetooth bonds & re-pair");

    NimBLEDevice::init("M5Atom-Host");
    NimBLEDevice::setSecurityAuth(true, false, true);
    NimBLEDevice::setSecurityIOCap(BLE_HS_IO_NO_INPUT_OUTPUT);

    NimBLEScan* pScan = NimBLEDevice::getScan();
    pScan->setScanCallbacks(&scanCallbacks, false);
    pScan->setActiveScan(true);
    pScan->setInterval(100);
    pScan->setWindow(99);

    int bonds = NimBLEDevice::getNumBonds();
    Serial.printf("[BLE] Saved bonds: %d\n", bonds);
    if (bonds > 0) {
        startScan("auto-reconnect to bonded device", true);
    } else {
        Serial.println("[BLE] Press the M5Atom button to pair a device.");
    }
}

void loop() {
    handleButton();

    if (pendingConnect && targetDevice != nullptr) {
        pendingConnect = false;
        const NimBLEAdvertisedDevice* adv = targetDevice;
        targetDevice = nullptr;
        if (!connectToDevice(adv)) {
            appState = AppState::IDLE;
        }
    }

    if (appState == AppState::CONNECTED) {
        if (toggleLedRequested) {
            toggleLedRequested = false;
            ledEnabled = !ledEnabled;
            applyColor(colorIndex);
        }
        if (colorDelta != 0) {
            int delta = colorDelta;
            colorDelta = 0;
            int nextIdx = ((int)colorIndex + delta) % (int)NUM_COLORS;
            if (nextIdx < 0) {
                nextIdx += (int)NUM_COLORS;
            }
            colorIndex = (size_t)nextIdx;
            applyColor(colorIndex);
        }
    }

    updateStatusLed();
    delay(10);
}
