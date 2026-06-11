#include <WiFi.h>
#include <MQTT.h>
#include "DHT.h"
#include <Adafruit_NeoPixel.h>
#include <math.h>

// ─── Credenciales ─────────────────────────────────────────────────────────────
const char ssid[]           = "Depto 701";
const char pass[]           = "Dperalta92";
const char mqtt_client_id[] = "ESP32_Bioplant";
const char mqtt_user[]      = "biomechanics-home";
const char mqtt_pass[]      = "du8bKKeWl3mLh3pZ";

// ─── Broker local (audio/MIDI, baja latencia) ─────────────────────────────────
// IP de tu Mac en la red local — actualizar si cambia
char mqtt_local_host[64] = "192.168.100.225";
int  mqtt_local_port      = 1883;
const char mqtt_local_id[]   = "ESP32_Bioplant_audio";

// ─── Sensores y Actuadores ────────────────────────────────────────────────────
// 1. AM2301A — temperatura y humedad
#define DHTPIN  4
#define DHTTYPE DHT21
DHT dht(DHTPIN, DHTTYPE);

// 2. Parche ECG en hoja 
const int touchPin = 15;

// 3. Tiras LED WS2812B
// Anillo principal (cerebro)
#define RING_PIN      14
#define RING_NUM_LEDS 300
Adafruit_NeoPixel ring(RING_NUM_LEDS, RING_PIN, NEO_GRB + NEO_KHZ800);

// 2 pilares audio-reactivos
#define PILLAR_L_PIN      26
#define PILLAR_R_PIN      27
#define PILLAR_NUM_LEDS   300
Adafruit_NeoPixel pillarL(PILLAR_NUM_LEDS, PILLAR_L_PIN, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel pillarR(PILLAR_NUM_LEDS, PILLAR_R_PIN, NEO_GRB + NEO_KHZ800);

float       touchEMA        = 400.0f;   
const float EMA_ALPHA       = 0.001f;   
const float TOUCH_RATIO     = 1.30f;    

// ─── Intervalos ───────────────────────────────────────────────────────────────
#define INTERVAL_AIRE  60000   
#define INTERVAL_RAW    1000   
#define INTERVAL_LEDS     16   // Refresco visual (~60 fps)

// ─── Topics MQTT ──────────────────────────────────────────────────────────────
#define T_TEMPERATURA "/casa/taller/ambiente/temperatura"
#define T_HUMEDAD     "/casa/taller/ambiente/humedad"
#define T_BASELINE    "/casa/taller/plantas/monstera/interaccion/baseline"
#define T_ESTADO      "/casa/taller/plantas/monstera/interaccion/estado"
#define T_RAW         "/casa/taller/plantas/monstera/interaccion/raw"

// Topics de control cerebral publicados por AYANAMI
#define T_BRAIN_LEVEL    "/casa/taller/brain/led/level"
#define T_BRAIN_CALM     "/casa/taller/brain/led/calm"
#define T_BRAIN_PULSE_HZ "/casa/taller/brain/led/pulse_hz"
#define T_BRAIN_MODE     "/casa/taller/brain/led/mode"
#define T_BRAIN_DELTA    "/casa/taller/brain/led/bands/delta"
#define T_BRAIN_THETA    "/casa/taller/brain/led/bands/theta"
#define T_BRAIN_ALPHA    "/casa/taller/brain/led/bands/alpha"
#define T_BRAIN_BETA     "/casa/taller/brain/led/bands/beta"
#define T_BRAIN_GAMMA    "/casa/taller/brain/led/bands/gamma"

// Baseline visual (publicado por AYANAMI)
#define T_BASE_ACTIVE    "/casa/taller/brain/led/baseline/active"
#define T_BASE_PROGRESS  "/casa/taller/brain/led/baseline/progress"
#define T_BASE_DURATION  "/casa/taller/brain/led/baseline/duration_sec"
#define T_BASE_PHASE     "/casa/taller/brain/led/baseline/phase"

// Audio features (publicado desde TouchDesigner)
#define T_AUDIO_RMS      "/casa/taller/audio/rms"
#define T_AUDIO_LOW      "/casa/taller/audio/low"
#define T_AUDIO_MID      "/casa/taller/audio/mid"
#define T_AUDIO_HIGH     "/casa/taller/audio/high"
#define T_AUDIO_ONSET    "/casa/taller/audio/onset"

// Control MIDI (mapeado en TouchDesigner y publicado por MQTT)
#define T_MIDI_MASTER    "/casa/taller/lights/midi/master"
#define T_MIDI_SPEED     "/casa/taller/lights/midi/speed"
#define T_MIDI_REACTION  "/casa/taller/lights/midi/reaction"
#define T_MIDI_COLORMIX  "/casa/taller/lights/midi/color_mix"

// Configuración remota de transporte MQTT (desde TouchDesigner o AYANAMI)
#define T_CFG_MODE        "/casa/taller/system/mqtt/mode"         // local|cloud|hybrid
#define T_CFG_LOCAL_HOST  "/casa/taller/system/mqtt/local/host"   // ej. 192.168.100.225
#define T_CFG_LOCAL_PORT  "/casa/taller/system/mqtt/local/port"   // ej. 1883
#define T_CFG_APPLY       "/casa/taller/system/mqtt/apply"        // cualquier payload
#define T_CFG_STATUS      "/casa/taller/system/mqtt/status"

// Geometría del anillo activo
#define RING_ACTIVE_START 60
#define RING_ACTIVE_END   249
#define RING_ACTIVE_COUNT (RING_ACTIVE_END - RING_ACTIVE_START + 1)

// Ruteo simplificado de pilares: usar desde LED 27 hasta el final de la tira.
// En una tira de 300 LEDs, LED 27..299 son 273 LEDs activos.
#define PILLAR_ACTIVE_START_LED 27
#define PILLAR_ACTIVE_LED_COUNT (PILLAR_NUM_LEDS - PILLAR_ACTIVE_START_LED)
#define PILLAR_ROWS             3
#define PILLAR_COLS             (PILLAR_ACTIVE_LED_COUNT / PILLAR_ROWS)

// Sensibilidad para audio-reactividad enfocada en bajos.
#define AUDIO_NOISE_GATE_RMS  0.05f
#define AUDIO_NOISE_GATE_LOW  0.06f
#define AUDIO_NOISE_GATE_MID  0.08f
#define AUDIO_NOISE_GATE_HIGH 0.10f

// ─── Estado interno ───────────────────────────────────────────────────────────
WiFiClient net;
MQTTClient client;

// Segundo cliente MQTT para audio/MIDI (broker local, sin credenciales)
WiFiClient netLocal;
MQTTClient clientLocal;

bool cloudEnabled = false;
bool localEnabled = true;
bool localReconfigurePending = false;
bool cloudReconfigurePending = false;
unsigned long lastCloudConnectAttemptMs = 0;

bool          lastTouchedState = false;
unsigned long lastAireMillis   = 0;
unsigned long lastRawMillis    = 0;
unsigned long lastLedMillis    = 0;

uint8_t pulseBrightness = 0;
bool    pulseUp         = true;

uint8_t brainLedLevel = 90;
float   brainCalm     = 0.5f;
float   brainPulseHz  = 0.25f;
String  brainMode     = "UMBRAL";
unsigned long lastBrainMsgMillis = 0;
float pulsePhase = 0.0f;

float brainDelta = 0.2f;
float brainTheta = 0.2f;
float brainAlpha = 0.2f;
float brainBeta  = 0.2f;
float brainGamma = 0.2f;

bool baselineActive = false;
float baselineProgress = 0.0f;
float baselineDurationSec = 30.0f;
String baselinePhase = "eeg";

float audioRms = 0.0f;
float audioLow = 0.0f;
float audioMid = 0.0f;
float audioHigh = 0.0f;
float audioOnset = 0.0f;
unsigned long lastAudioMsgMillis = 0;

float lowEnv = 0.0f;
float midEnv = 0.0f;
float highEnv = 0.0f;
float onsetFlash = 0.0f;

float midiMaster = 1.0f;
float midiSpeed = 0.5f;
float midiReaction = 0.5f;
float midiColorMix = 0.5f;

float shimmerPhase = 0.0f;

uint8_t ringOrbColors[5][3] = {
  {123,  45,  38}, // delta
  { 75,  55, 137}, // theta
  { 63, 166, 124}, // alpha
  {216, 154,  42}, // beta
  {232, 215, 168}, // gamma
};

float clamp01(float v) {
  if (v < 0.0f) return 0.0f;
  if (v > 1.0f) return 1.0f;
  return v;
}

int pillarPhysicalIndex(int row, int col) {
  if (row < 0 || row >= PILLAR_ROWS) return -1;
  if (col < 0 || col >= PILLAR_COLS) return -1;

  int serpentineCol = (row % 2 == 0) ? col : (PILLAR_COLS - 1 - col);
  int idx = PILLAR_ACTIVE_START_LED + (row * PILLAR_COLS) + serpentineCol;
  if (idx < PILLAR_ACTIVE_START_LED || idx >= PILLAR_NUM_LEDS) return -1;
  return idx;
}

void clearStrip(Adafruit_NeoPixel &s) {
  for (int i = 0; i < s.numPixels(); i++) {
    s.setPixelColor(i, s.Color(0, 0, 0));
  }
}

void renderRingBaseline() {
  float pct = clamp01(baselineProgress / 100.0f);
  int litCount = (int)roundf(pct * RING_ACTIVE_COUNT);

  uint8_t pr = 70, pg = 130, pb = 255;
  if (baselinePhase == "acc_neutral") {
    pr = 75; pg = 55; pb = 137;
  } else if (baselinePhase == "acc_movement") {
    pr = 216; pg = 154; pb = 42;
  }

  for (int i = 0; i < RING_ACTIVE_START; i++) ring.setPixelColor(i, ring.Color(0, 0, 0));
  for (int i = RING_ACTIVE_END + 1; i < ring.numPixels(); i++) ring.setPixelColor(i, ring.Color(0, 0, 0));

  for (int i = RING_ACTIVE_START; i <= RING_ACTIVE_END; i++) {
    int idx = i - RING_ACTIVE_START;
    if (idx < litCount) {
      ring.setPixelColor(i, ring.Color(pr, pg, pb));
    } else {
      ring.setPixelColor(i, ring.Color(3, 3, 3));
    }
  }
}

void renderRingBrain(bool isTouched) {
  for (int i = 0; i < RING_ACTIVE_START; i++) ring.setPixelColor(i, ring.Color(0, 0, 0));
  for (int i = RING_ACTIVE_END + 1; i < ring.numPixels(); i++) ring.setPixelColor(i, ring.Color(0, 0, 0));

  if (isTouched) {
    uint8_t touchBoost = max((int)brainLedLevel, 150);
    for (int i = RING_ACTIVE_START; i <= RING_ACTIVE_END; i++) {
      ring.setPixelColor(i, ring.Color(0, touchBoost, 255));
    }
    return;
  }

  bool brainSignalFresh = (millis() - lastBrainMsgMillis) < 10000;
  uint8_t targetLevel = brainSignalFresh ? brainLedLevel : 80;

  pulsePhase += 2.0f * PI * brainPulseHz * (INTERVAL_LEDS / 1000.0f);
  if (pulsePhase > 2.0f * PI) pulsePhase -= 2.0f * PI;
  float pulseWave = 0.5f + 0.5f * sinf(pulsePhase);

  uint8_t dynamicLevel = (uint8_t)constrain((int)(targetLevel * (0.25f + 0.75f * pulseWave)), 8, 255);
  uint8_t r = 30, g = 90, b = 140;

  if (brainMode == "TENSION") {
    r = 255; g = 55; b = 15;
  } else if (brainMode == "INMERSION") {
    r = 20; g = 185; b = 135;
  } else if (brainMode == "VOID") {
    r = 52; g = 32; b = 150;
  }

  float calmBoost = 0.65f + 0.35f * brainCalm;
  r = (uint8_t)constrain((int)(r * calmBoost * (dynamicLevel / 255.0f)), 0, 255);
  g = (uint8_t)constrain((int)(g * calmBoost * (dynamicLevel / 255.0f)), 0, 255);
  b = (uint8_t)constrain((int)(b * calmBoost * (dynamicLevel / 255.0f)), 0, 255);

  for (int i = RING_ACTIVE_START; i <= RING_ACTIVE_END; i++) {
    ring.setPixelColor(i, ring.Color(r, g, b));
  }
}

void renderPillarsAudio() {
  bool audioFresh = (millis() - lastAudioMsgMillis) < 5000;
  float targetLow = audioFresh ? clamp01(audioLow) : 0.0f;

  if (targetLow < AUDIO_NOISE_GATE_LOW) targetLow = 0.0f;

  // Respuesta casi inmediata al bajo para minimizar latencia percibida.
  lowEnv += (targetLow - lowEnv) * (0.28f + midiReaction * 0.22f);

  float speed = 0.3f + (midiSpeed * 2.5f);
  shimmerPhase += speed * (INTERVAL_LEDS / 1000.0f);
  if (shimmerPhase > 2.0f * PI) shimmerPhase -= 2.0f * PI;

  clearStrip(pillarL);
  clearStrip(pillarR);

  float bassLevel = clamp01(targetLow * 1.95f);
  float rowLevels[3] = { bassLevel, bassLevel, bassLevel };
  float master = clamp01(midiMaster);

  for (int row = 0; row < PILLAR_ROWS; row++) {
    float level = clamp01(rowLevels[row]);
    float rowPulse = 0.90f + 0.10f * sinf(shimmerPhase + row * 1.1f);
    float intensity = level * rowPulse * master;

    for (int col = 0; col < PILLAR_COLS; col++) {
      int idxL = pillarPhysicalIndex(row, col);
      int idxR = pillarPhysicalIndex(row, PILLAR_COLS - 1 - col);
      if (idxL < 0 || idxR < 0) continue;

      float baseIntensity = intensity;

      uint8_t ar = (row == 0) ? 255 : (row == 1 ? 60 : 120);
      uint8_t ag = (row == 0) ? 80  : (row == 1 ? 220 : 80);
      uint8_t ab = (row == 0) ? 30  : (row == 1 ? 120 : 255);

      int brainMixIdx = (row == 0) ? 3 : (row == 1 ? 2 : 1);
      uint8_t br = ringOrbColors[brainMixIdx][0];
      uint8_t bg = ringOrbColors[brainMixIdx][1];
      uint8_t bb = ringOrbColors[brainMixIdx][2];
      float cm = clamp01(midiColorMix);

      float r = ((1.0f - cm) * ar + cm * br) * baseIntensity;
      float g = ((1.0f - cm) * ag + cm * bg) * baseIntensity;
      float b = ((1.0f - cm) * ab + cm * bb) * baseIntensity;

      uint8_t rr = (uint8_t)constrain((int)r, 0, 255);
      uint8_t gg = (uint8_t)constrain((int)g, 0, 255);
      uint8_t bb2 = (uint8_t)constrain((int)b, 0, 255);

      pillarL.setPixelColor(idxL, pillarL.Color(rr, gg, bb2));
      pillarR.setPixelColor(idxR, pillarR.Color(rr, gg, bb2));
    }
  }
}

void messageReceived(String &topic, String &payload) {
  payload.trim();

  if (topic == T_CFG_MODE) {
    String mode = payload;
    mode.toLowerCase();
    if (mode == "local") {
      cloudEnabled = false;
      localEnabled = true;
      cloudReconfigurePending = true;
    } else if (mode == "cloud") {
      cloudEnabled = true;
      localEnabled = true;
      cloudReconfigurePending = true;
    } else if (mode == "hybrid") {
      cloudEnabled = true;
      localEnabled = true;
      cloudReconfigurePending = true;
    }
    return;
  } else if (topic == T_CFG_LOCAL_HOST) {
    payload.toCharArray(mqtt_local_host, sizeof(mqtt_local_host));
    localReconfigurePending = true;
    return;
  } else if (topic == T_CFG_LOCAL_PORT) {
    int newPort = payload.toInt();
    if (newPort > 0 && newPort <= 65535) {
      mqtt_local_port = newPort;
      localReconfigurePending = true;
    }
    return;
  } else if (topic == T_CFG_APPLY) {
    localReconfigurePending = true;
    cloudReconfigurePending = true;
    return;
  }

  if (topic == T_BRAIN_LEVEL) {
    brainLedLevel = (uint8_t)constrain(payload.toInt(), 0, 255);
  } else if (topic == T_BRAIN_CALM) {
    brainCalm = constrain(payload.toFloat(), 0.0f, 1.0f);
  } else if (topic == T_BRAIN_PULSE_HZ) {
    brainPulseHz = constrain(payload.toFloat(), 0.05f, 1.50f);
  } else if (topic == T_BRAIN_MODE) {
    brainMode = payload;
    brainMode.toUpperCase();
  } else if (topic == T_BRAIN_DELTA) {
    brainDelta = fmaxf(0.0f, payload.toFloat());
  } else if (topic == T_BRAIN_THETA) {
    brainTheta = fmaxf(0.0f, payload.toFloat());
  } else if (topic == T_BRAIN_ALPHA) {
    brainAlpha = fmaxf(0.0f, payload.toFloat());
  } else if (topic == T_BRAIN_BETA) {
    brainBeta = fmaxf(0.0f, payload.toFloat());
  } else if (topic == T_BRAIN_GAMMA) {
    brainGamma = fmaxf(0.0f, payload.toFloat());
  } else if (topic == T_BASE_ACTIVE) {
    baselineActive = payload.toInt() > 0;
    if (!baselineActive) baselineProgress = 100.0f;
  } else if (topic == T_BASE_PROGRESS) {
    baselineProgress = constrain(payload.toFloat(), 0.0f, 100.0f);
  } else if (topic == T_BASE_DURATION) {
    baselineDurationSec = fmaxf(1.0f, payload.toFloat());
  } else if (topic == T_BASE_PHASE) {
    baselinePhase = payload;
  } else if (topic == T_AUDIO_RMS) {
    audioRms = clamp01(payload.toFloat());
    lastAudioMsgMillis = millis();
  } else if (topic == T_AUDIO_LOW) {
    audioLow = clamp01(payload.toFloat());
    lastAudioMsgMillis = millis();
  } else if (topic == T_AUDIO_MID) {
    audioMid = clamp01(payload.toFloat());
    lastAudioMsgMillis = millis();
  } else if (topic == T_AUDIO_HIGH) {
    audioHigh = clamp01(payload.toFloat());
    lastAudioMsgMillis = millis();
  } else if (topic == T_AUDIO_ONSET) {
    audioOnset = clamp01(payload.toFloat());
    lastAudioMsgMillis = millis();
  } else if (topic == T_MIDI_MASTER) {
    midiMaster = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_SPEED) {
    midiSpeed = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_REACTION) {
    midiReaction = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_COLORMIX) {
    midiColorMix = clamp01(payload.toFloat());
  }

  lastBrainMsgMillis = millis();
}

void subscribeBrainTopics() {
  if (!cloudEnabled || !client.connected()) return;
  client.subscribe(T_BRAIN_LEVEL);
  client.subscribe(T_BRAIN_CALM);
  client.subscribe(T_BRAIN_PULSE_HZ);
  client.subscribe(T_BRAIN_MODE);
  client.subscribe(T_BRAIN_DELTA);
  client.subscribe(T_BRAIN_THETA);
  client.subscribe(T_BRAIN_ALPHA);
  client.subscribe(T_BRAIN_BETA);
  client.subscribe(T_BRAIN_GAMMA);
  client.subscribe(T_BASE_ACTIVE);
  client.subscribe(T_BASE_PROGRESS);
  client.subscribe(T_BASE_DURATION);
  client.subscribe(T_BASE_PHASE);
  Serial.println("[MQTT] Suscrito a topics brain-led de AYANAMI");
}

void subscribeAudioTopics() {
  if (!localEnabled || !clientLocal.connected()) return;
  clientLocal.subscribe(T_AUDIO_RMS);
  clientLocal.subscribe(T_AUDIO_LOW);
  clientLocal.subscribe(T_AUDIO_MID);
  clientLocal.subscribe(T_AUDIO_HIGH);
  clientLocal.subscribe(T_AUDIO_ONSET);
  clientLocal.subscribe(T_MIDI_MASTER);
  clientLocal.subscribe(T_MIDI_SPEED);
  clientLocal.subscribe(T_MIDI_REACTION);
  clientLocal.subscribe(T_MIDI_COLORMIX);
  Serial.println("[MQTT-LOCAL] Suscrito a topics audio/midi");
}

void subscribeConfigTopics() {
  if (!clientLocal.connected()) return;
  clientLocal.subscribe(T_CFG_MODE);
  clientLocal.subscribe(T_CFG_LOCAL_HOST);
  clientLocal.subscribe(T_CFG_LOCAL_PORT);
  clientLocal.subscribe(T_CFG_APPLY);
}

void publishConfigStatus() {
  if (!clientLocal.connected()) return;
  String mode = cloudEnabled ? "hybrid" : "local";
  String status = "mode=" + mode + ";local_host=" + String(mqtt_local_host) + ";local_port=" + String(mqtt_local_port);
  clientLocal.publish(T_CFG_STATUS, status);
}

void applyPendingMqttConfig() {
  if (localReconfigurePending) {
    if (clientLocal.connected()) clientLocal.disconnect();
    clientLocal.begin(mqtt_local_host, mqtt_local_port, netLocal);
    localReconfigurePending = false;
    Serial.printf("[CFG] Broker local actualizado a %s:%d\n", mqtt_local_host, mqtt_local_port);
  }

  if (cloudReconfigurePending) {
    if (!cloudEnabled && client.connected()) {
      client.disconnect();
      Serial.println("[CFG] Cloud desactivado por comando remoto");
    }
    cloudReconfigurePending = false;
  }
}

void ensureCloudConnection() {
  if (!cloudEnabled) return;
  if (client.connected()) return;
  if ((millis() - lastCloudConnectAttemptMs) < 3000) return;

  lastCloudConnectAttemptMs = millis();
  Serial.print("Conectando Shiftr...");
  if (client.connect(mqtt_client_id, mqtt_user, mqtt_pass)) {
    Serial.println(" OK");
    subscribeBrainTopics();
  } else {
    Serial.println(" fallo (reintentando)");
  }
}

void connect() {
  Serial.print("Conectando WiFi...");
  while (WiFi.status() != WL_CONNECTED) { Serial.print("."); delay(1000); }
  Serial.println("\n¡WiFi OK!");

  ensureCloudConnection();

  if (localEnabled) {
    Serial.print("Conectando broker local...");
    int attempts = 0;
    while (!clientLocal.connect(mqtt_local_id) && attempts < 10) {
      Serial.print("."); delay(500); attempts++;
    }
    if (clientLocal.connected()) {
      Serial.println("\n¡Broker local OK!");
      subscribeAudioTopics();
      subscribeConfigTopics();
      publishConfigStatus();
    } else {
      Serial.println("\n[WARN] Broker local no disponible - audio sin reactividad");
    }
  }
}

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_11dBm);
  WiFi.setSleep(false);

  dht.begin();

  // Iniciar LEDs
  ring.begin();
  ring.setBrightness(60);
  ring.show();

  pillarL.begin();
  pillarL.setBrightness(120);
  pillarL.show();

  pillarR.begin();
  pillarR.setBrightness(120);
  pillarR.show();

  WiFi.begin(ssid, pass);
  client.begin("biomechanics-home.cloud.shiftr.io", net);
  client.onMessage(messageReceived);
  clientLocal.begin(mqtt_local_host, mqtt_local_port, netLocal);
  clientLocal.onMessage(messageReceived);
  connect();
}

void loop() {
  client.loop();
  clientLocal.loop();
  applyPendingMqttConfig();
  delay(10);
  ensureCloudConnection();
  if (localEnabled && !clientLocal.connected()) {
    if (clientLocal.connect(mqtt_local_id)) subscribeAudioTopics();
    if (clientLocal.connected()) {
      subscribeConfigTopics();
      publishConfigStatus();
    }
  }

  unsigned long now = millis();

  // ── 1. LECTURA CAPACITIVA ───────────────────────────────────────────────────
  int   rawTouch = touchRead(touchPin);
  bool  isTouched = (rawTouch > touchEMA * TOUCH_RATIO);

  if (!isTouched) {
    touchEMA = EMA_ALPHA * rawTouch + (1.0f - EMA_ALPHA) * touchEMA;
  }

  if (isTouched != lastTouchedState) {
    lastTouchedState = isTouched;
    clientLocal.publish(T_ESTADO, isTouched ? "TOCADO" : "LIBRE");
    Serial.printf("[TOUCH] → %s  (raw=%d  ema=%.1f  umbral=%.1f)\n",
                  isTouched ? "TOCADO" : "LIBRE", rawTouch, touchEMA, touchEMA * TOUCH_RATIO);
  }

  // ── 2. ANIMACIÓN DE LUCES (No bloqueante) ───────────────────────────────────
  if (now - lastLedMillis > INTERVAL_LEDS) {
    lastLedMillis = now;

    if (baselineActive) {
      renderRingBaseline();
    } else {
      renderRingBrain(isTouched);
    }

    renderPillarsAudio();

    ring.show();
    pillarL.show();
    pillarR.show();
  }

  // ── 3. ENVÍO RAW (MQTT) + PRINT SERIAL ──────────────────────────────────────
  if (now - lastRawMillis > INTERVAL_RAW) {
    lastRawMillis = now;
    float ratio = (float)rawTouch / touchEMA;
    clientLocal.publish(T_RAW, String(ratio, 2));
    Serial.printf("[RAW]   raw=%d  ema=%.1f  ratio=%.2f%s\n",
                  rawTouch, touchEMA, ratio, isTouched ? "  ← TOCADO" : "");
  }

  // ── 4. SENSORES AMBIENTALES + PRINT SERIAL ──────────────────────────────────
  if (now - lastAireMillis > INTERVAL_AIRE) {
    lastAireMillis = now;
    clientLocal.publish(T_BASELINE, String(touchEMA, 1));
    Serial.printf("[BASE]  ema=%.1f\n", touchEMA);

    float h = dht.readHumidity();
    float t = dht.readTemperature();
    if (!isnan(t)) { clientLocal.publish(T_TEMPERATURA, String(t, 1)); }
    if (!isnan(h)) { clientLocal.publish(T_HUMEDAD,     String(h, 1)); }
    Serial.printf("[AIRE]  Temp: %.1f°C  Hum: %.1f%%\n", t, h);
  }
}
