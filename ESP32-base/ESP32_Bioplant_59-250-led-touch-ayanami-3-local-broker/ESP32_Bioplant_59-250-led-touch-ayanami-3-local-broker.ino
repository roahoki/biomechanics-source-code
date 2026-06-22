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
char mqtt_local_host[64] = "192.168.100.233";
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

float       touchEMA            = 400.0f;
bool        touchBaselineReady  = false;
const float EMA_ALPHA_IDLE      = 0.020f;
const float EMA_ALPHA_TOUCHED   = 0.0f;   // EMA congelado durante toque — evita drift del umbral
const float TOUCH_PRESS_RATIO    = 0.80f;  // dispara cuando raw cae al 80% del baseline
const float TOUCH_RELEASE_RATIO  = 0.72f;  // suelta cuando raw sube sobre el 72% (más fácil de escapar)
const unsigned long TOUCH_MAX_HELD_MS = 8000; // fuerza LIBRE si queda stuck > 8s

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
#define T_CALIBRATE   "/casa/taller/plantas/monstera/interaccion/calibrar"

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

// Color pillars desde TouchDesigner
#define T_PILLAR_HUE     "/casa/taller/lights/color/hue"
#define T_PILLAR_SAT     "/casa/taller/lights/color/sat"
#define T_PILLAR_VAL     "/casa/taller/lights/color/val"

// FX disparados desde Launchpad
#define T_FX_CENTER_BLAST "/casa/taller/lights/fx/center_blast"
#define T_FX_SPOT_LEFT    "/casa/taller/lights/fx/spot_left"
#define T_FX_SPOT_RIGHT   "/casa/taller/lights/fx/spot_right"
#define T_FX_SPOT_BOTH    "/casa/taller/lights/fx/spot_both"

// Control MIDI (mapeado en TouchDesigner y publicado por MQTT)
#define T_MIDI_MASTER    "/casa/taller/lights/midi/master"
#define T_MIDI_SPEED     "/casa/taller/lights/midi/speed"
#define T_MIDI_REACTION  "/casa/taller/lights/midi/reaction"
#define T_MIDI_COLORMIX  "/casa/taller/lights/midi/color_mix"

// Segmentos configurables (layout inicial: derecha=ring, izquierda=pillarL)
#define T_SEG_ENABLE         "/casa/taller/lights/segments/enabled"
#define T_SEG_LEFT_ENABLE    "/casa/taller/lights/segments/left/enabled"
#define T_SEG_LEFT_START     "/casa/taller/lights/segments/left/start"
#define T_SEG_LEFT_END       "/casa/taller/lights/segments/left/end"
#define T_SEG_LEFT_DIR       "/casa/taller/lights/segments/left/dir"
#define T_SEG_RIGHT_ENABLE   "/casa/taller/lights/segments/right/enabled"
#define T_SEG_RIGHT_START    "/casa/taller/lights/segments/right/start"
#define T_SEG_RIGHT_END      "/casa/taller/lights/segments/right/end"
#define T_SEG_RIGHT_DIR      "/casa/taller/lights/segments/right/dir"
#define T_SEG_LEFT_MODIFIER  "/casa/taller/lights/segments/left/modifier"
#define T_SEG_RIGHT_MODIFIER "/casa/taller/lights/segments/right/modifier"

// Configuración remota de transporte MQTT (desde TouchDesigner o AYANAMI)
#define T_CFG_MODE        "/casa/taller/system/mqtt/mode"         // local|cloud|hybrid
#define T_CFG_LOCAL_HOST  "/casa/taller/system/mqtt/local/host"   // ej. 192.168.100.225
#define T_CFG_LOCAL_PORT  "/casa/taller/system/mqtt/local/port"   // ej. 1883
#define T_CFG_APPLY       "/casa/taller/system/mqtt/apply"        // cualquier payload
#define T_CFG_STATUS      "/casa/taller/system/mqtt/status"

// Geometría del anillo activo
#define RING_ACTIVE_START 181
#define RING_ACTIVE_END   299
#define RING_ACTIVE_COUNT (RING_ACTIVE_END - RING_ACTIVE_START + 1)

// Para sostener brillo alto sin resets, usar solo la cola de la tira.
#define PILLAR_ACTIVE_LED_COUNT 90
#define PILLAR_ACTIVE_START_LED (PILLAR_NUM_LEDS - PILLAR_ACTIVE_LED_COUNT)
#define PILLAR_BOTTOM_LED       PILLAR_ACTIVE_START_LED
#define PILLAR_TOP_LED          (PILLAR_NUM_LEDS - 1)
#define PILLAR_CENTER_LED       (PILLAR_ACTIVE_START_LED + (PILLAR_ACTIVE_LED_COUNT / 2))

// Tope global de intensidad para evitar picos de corriente.
#define PILLAR_MASTER_CAP 0.55f

// Sensibilidad para audio-reactividad enfocada en bajos.
#define AUDIO_NOISE_GATE_RMS  0.05f
#define AUDIO_NOISE_GATE_LOW  0.06f
#define AUDIO_NOISE_GATE_MID  0.08f
#define AUDIO_NOISE_GATE_HIGH 0.10f

// Respuesta del bajo: mantener corto, caer rápido, y evitar parpadeo decorativo.
#define AUDIO_SIGNAL_HOLD_MS 220
#define BASS_ATTACK_COEFF    0.72f
#define BASS_RELEASE_COEFF   0.38f
#define ROW_PULSE_DEPTH      0.015f

#define MID_ATTACK_COEFF     0.34f
#define MID_RELEASE_COEFF    0.18f
#define HIGH_ATTACK_COEFF    0.28f
#define HIGH_RELEASE_COEFF   0.14f

#define FX_CENTER_BLAST_MS   900
#define FX_SPOT_HOLD_MS      1400

#define CURSOR_FADE_IN_MS    80
#define CURSOR_HOLD_MS       350
#define CURSOR_FADE_OUT_MS   500

// ─── Estado interno ───────────────────────────────────────────────────────────
WiFiClient net;
MQTTClient client(512);

// Segundo cliente MQTT para audio/MIDI (broker local, sin credenciales)
WiFiClient netLocal;
MQTTClient clientLocal(512);

bool cloudEnabled = false;  // activar solo cuando AYANAMI/EEG esté en uso
bool localEnabled = true;
bool localReconfigurePending = false;
bool cloudReconfigurePending = false;
unsigned long lastCloudConnectAttemptMs = 0;
unsigned long lastLocalConnectAttemptMs = 0;

bool          lastTouchedState = false;
bool          touchRecalibrateRequested = false;
unsigned long touchStartMs = 0;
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

float pillarHue = 0.08f;
float pillarSat = 0.85f;
float pillarVal = 0.85f;

float lowEnv = 0.0f;
float midEnv = 0.0f;
float highEnv = 0.0f;
float onsetFlash = 0.0f;

float midiMaster = 1.0f;
float midiSpeed = 0.5f;
float midiReaction = 0.5f;
float midiColorMix = 0.5f;

struct SegmentConfig {
  bool enabled;
  int start;
  int end;
  int dir;
};

bool segmentedLayoutEnabled = true;
SegmentConfig segLeft  = { true, PILLAR_BOTTOM_LED, PILLAR_TOP_LED, 1 };
SegmentConfig segRight = { true, RING_ACTIVE_START, RING_ACTIVE_END, 1 };

float shimmerPhase = 0.0f;

unsigned long fxCenterBlastStartMs = 0;
unsigned long fxSpotLeftStartMs = 0;
unsigned long fxSpotRightStartMs = 0;
unsigned long fxSpotBothStartMs = 0;

unsigned long cursorLeftStartMs  = 0;
unsigned long cursorLeftEndMs    = 0;
unsigned long cursorRightStartMs = 0;
unsigned long cursorRightEndMs   = 0;

// ─── Modificador planta ───────────────────────────────────────────────────────
#define PLANT_PULSE_R 140
#define PLANT_PULSE_G 210
#define PLANT_PULSE_B 255
#define MAX_PLANT_PULSES 6

struct PlantPulse {
  float position;   // 0..1 a lo largo del segmento (cabeza)
  float brightness; // 0..1
  float speed;      // fracción de segmento por segundo
  float tailLen;    // longitud de cola como fracción del segmento
  bool  active;
};

PlantPulse plantPulsesL[MAX_PLANT_PULSES];
PlantPulse plantPulsesR[MAX_PLANT_PULSES];

int   segLeftModifier  = 0;
int   segRightModifier = 0;
float plantSignalRatio = 1.0f;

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

void hsvToRgb(float h, float s, float v, uint8_t &r, uint8_t &g, uint8_t &b) {
  h = clamp01(h);
  s = clamp01(s);
  v = clamp01(v);

  float hh = h * 6.0f;
  int i = (int)floorf(hh);
  float f = hh - i;
  float p = v * (1.0f - s);
  float q = v * (1.0f - s * f);
  float t = v * (1.0f - s * (1.0f - f));

  float rr = 0.0f, gg = 0.0f, bb = 0.0f;
  switch (i % 6) {
    case 0: rr = v; gg = t; bb = p; break;
    case 1: rr = q; gg = v; bb = p; break;
    case 2: rr = p; gg = v; bb = t; break;
    case 3: rr = p; gg = q; bb = v; break;
    case 4: rr = t; gg = p; bb = v; break;
    case 5: rr = v; gg = p; bb = q; break;
  }

  r = (uint8_t)constrain((int)(rr * 255.0f), 0, 255);
  g = (uint8_t)constrain((int)(gg * 255.0f), 0, 255);
  b = (uint8_t)constrain((int)(bb * 255.0f), 0, 255);
}

int pillarPhysicalIndexFromHeight(int h) {
  if (h < 0 || h >= PILLAR_ACTIVE_LED_COUNT) return -1;
  int idx = PILLAR_BOTTOM_LED + h;
  if (idx < PILLAR_BOTTOM_LED || idx > PILLAR_TOP_LED) return -1;
  return idx;
}

void clearStrip(Adafruit_NeoPixel &s) {
  for (int i = 0; i < s.numPixels(); i++) {
    s.setPixelColor(i, s.Color(0, 0, 0));
  }
}

int clampLedIndex(Adafruit_NeoPixel &s, int idx) {
  if (idx < 0) return 0;
  int maxIdx = s.numPixels() - 1;
  if (idx > maxIdx) return maxIdx;
  return idx;
}

void sanitizeSegment(Adafruit_NeoPixel &s, SegmentConfig &seg) {
  seg.start = clampLedIndex(s, seg.start);
  seg.end = clampLedIndex(s, seg.end);
  seg.dir = (seg.dir >= 0) ? 1 : -1;
}

int segmentLedCount(const SegmentConfig &seg) {
  return abs(seg.end - seg.start) + 1;
}

int segmentPhysicalIndex(const SegmentConfig &seg, int logicalPos) {
  int count = segmentLedCount(seg);
  if (count <= 0) return seg.start;
  if (logicalPos < 0) logicalPos = 0;
  if (logicalPos >= count) logicalPos = count - 1;

  int p = (seg.dir >= 0) ? logicalPos : (count - 1 - logicalPos);
  if (seg.end >= seg.start) {
    return seg.start + p;
  }
  return seg.start - p;
}

float segmentPosition01(const SegmentConfig &seg, int logicalPos) {
  int count = segmentLedCount(seg);
  if (count <= 1) return 0.0f;
  return (float)logicalPos / (float)(count - 1);
}

void renderAudioOnSegment(
  Adafruit_NeoPixel &strip,
  const SegmentConfig &seg,
  float bassLevel,
  float reaction,
  float master,
  uint8_t baseR,
  uint8_t baseG,
  uint8_t baseB,
  bool blastActive,
  float blastProgress,
  bool spotLeftActive,
  bool spotRightActive,
  bool spotBothActive
) {
  if (!seg.enabled) return;

  int count = segmentLedCount(seg);
  if (count <= 0) return;

  float maxRadius = (count * 0.5f) + 2.0f;
  float center = (count - 1) * 0.5f;

  for (int p = 0; p < count; p++) {
    int idx = segmentPhysicalIndex(seg, p);
    float y = segmentPosition01(seg, p);                              // 0=inicio logico, 1=final logico
    float midWeight = 1.0f - fabsf(y - 0.5f) * 2.0f;                 // pico al centro
    if (midWeight < 0.0f) midWeight = 0.0f;
    float highWeight = y;

    float baseIntensity = clamp01(
      (bassLevel * 0.78f) +
      (midEnv * 0.68f * midWeight * reaction) +
      (highEnv * 0.85f * highWeight * reaction)
    ) * master;

    float fxBoost = 0.0f;
    if (blastActive) {
      float radius = blastProgress * maxRadius;
      float distCenter = fabsf((float)p - center);
      float ringBand = 1.9f;
      float ringPulse = 1.0f - fabsf(distCenter - radius) / ringBand;
      if (ringPulse > 0.0f) {
        fxBoost = fmaxf(fxBoost, ringPulse * (1.0f - blastProgress));
      }
    }

    // En layout horizontal: spot_left = inicio logico, spot_right = final logico.
    if (spotLeftActive || spotBothActive) {
      float left = 1.0f - (float)p / 7.0f;
      if (left > 0.0f) fxBoost = fmaxf(fxBoost, left * 0.95f);
    }
    if (spotRightActive || spotBothActive) {
      float right = 1.0f - (float)(count - 1 - p) / 7.0f;
      if (right > 0.0f) fxBoost = fmaxf(fxBoost, right * 0.95f);
    }

    float finalIntensity = clamp01(baseIntensity + fxBoost * master);
    uint8_t rr = (uint8_t)constrain((int)(baseR * finalIntensity), 0, 255);
    uint8_t gg = (uint8_t)constrain((int)(baseG * finalIntensity), 0, 255);
    uint8_t bb2 = (uint8_t)constrain((int)(baseB * finalIntensity), 0, 255);
    strip.setPixelColor(idx, strip.Color(rr, gg, bb2));
  }
}

void renderDualStripsSegmented(bool isTouched) {
  unsigned long now = millis();
  bool audioFresh = (millis() - lastAudioMsgMillis) < AUDIO_SIGNAL_HOLD_MS;
  float targetLow = audioFresh ? clamp01(audioLow) : 0.0f;
  float targetMid = audioFresh ? clamp01(audioMid) : 0.0f;
  float targetHigh = audioFresh ? clamp01(audioHigh) : 0.0f;

  if (targetLow < AUDIO_NOISE_GATE_LOW) targetLow = 0.0f;
  if (targetMid < AUDIO_NOISE_GATE_MID) targetMid = 0.0f;
  if (targetHigh < AUDIO_NOISE_GATE_HIGH) targetHigh = 0.0f;

  float lowCoeff = (targetLow > lowEnv) ? BASS_ATTACK_COEFF : BASS_RELEASE_COEFF;
  float midCoeff = (targetMid > midEnv) ? MID_ATTACK_COEFF : MID_RELEASE_COEFF;
  float highCoeff = (targetHigh > highEnv) ? HIGH_ATTACK_COEFF : HIGH_RELEASE_COEFF;

  lowEnv += (targetLow - lowEnv) * lowCoeff;
  midEnv += (targetMid - midEnv) * midCoeff;
  highEnv += (targetHigh - highEnv) * highCoeff;

  if (lowEnv < 0.003f) lowEnv = 0.0f;
  if (midEnv < 0.003f) midEnv = 0.0f;
  if (highEnv < 0.003f) highEnv = 0.0f;

  sanitizeSegment(ring, segRight);
  sanitizeSegment(pillarL, segLeft);

  clearStrip(ring);
  clearStrip(pillarL);
  clearStrip(pillarR);

  if (isTouched) {
    uint8_t touchBoost = max((int)brainLedLevel, 150);
    int rightCount = segmentLedCount(segRight);
    int leftCount = segmentLedCount(segLeft);
    if (segRight.enabled) {
      for (int p = 0; p < rightCount; p++) {
        int idx = segmentPhysicalIndex(segRight, p);
        ring.setPixelColor(idx, ring.Color(0, touchBoost, 255));
      }
    }
    if (segLeft.enabled) {
      for (int p = 0; p < leftCount; p++) {
        int idx = segmentPhysicalIndex(segLeft, p);
        pillarL.setPixelColor(idx, pillarL.Color(0, touchBoost, 255));
      }
    }
    return;
  }

  float bassLevel = clamp01((targetLow * 0.82f + lowEnv * 0.18f) * 2.05f);
  float reaction = 0.45f + 0.85f * clamp01(midiReaction);
  float master = clamp01(midiMaster) * PILLAR_MASTER_CAP;
  uint8_t baseR, baseG, baseB;
  hsvToRgb(pillarHue, pillarSat, pillarVal, baseR, baseG, baseB);

  bool blastActive = (now - fxCenterBlastStartMs) < FX_CENTER_BLAST_MS;
  float blastProgress = blastActive ? clamp01((float)(now - fxCenterBlastStartMs) / (float)FX_CENTER_BLAST_MS) : 1.0f;
  bool spotLeftActive = (now - fxSpotLeftStartMs) < FX_SPOT_HOLD_MS;
  bool spotRightActive = (now - fxSpotRightStartMs) < FX_SPOT_HOLD_MS;
  bool spotBothActive = (now - fxSpotBothStartMs) < FX_SPOT_HOLD_MS;

  renderAudioOnSegment(
    ring,
    segRight,
    bassLevel,
    reaction,
    master,
    baseR,
    baseG,
    baseB,
    blastActive,
    blastProgress,
    spotLeftActive,
    spotRightActive,
    spotBothActive
  );

  renderAudioOnSegment(
    pillarL,
    segLeft,
    bassLevel,
    reaction,
    master,
    baseR,
    baseG,
    baseB,
    blastActive,
    blastProgress,
    spotLeftActive,
    spotRightActive,
    spotBothActive
  );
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
  unsigned long now = millis();
  bool audioFresh = (millis() - lastAudioMsgMillis) < AUDIO_SIGNAL_HOLD_MS;
  float targetLow = audioFresh ? clamp01(audioLow) : 0.0f;
  float targetMid = audioFresh ? clamp01(audioMid) : 0.0f;
  float targetHigh = audioFresh ? clamp01(audioHigh) : 0.0f;

  if (targetLow < AUDIO_NOISE_GATE_LOW) targetLow = 0.0f;
  if (targetMid < AUDIO_NOISE_GATE_MID) targetMid = 0.0f;
  if (targetHigh < AUDIO_NOISE_GATE_HIGH) targetHigh = 0.0f;

  float lowCoeff = (targetLow > lowEnv) ? BASS_ATTACK_COEFF : BASS_RELEASE_COEFF;
  float midCoeff = (targetMid > midEnv) ? MID_ATTACK_COEFF : MID_RELEASE_COEFF;
  float highCoeff = (targetHigh > highEnv) ? HIGH_ATTACK_COEFF : HIGH_RELEASE_COEFF;

  lowEnv += (targetLow - lowEnv) * lowCoeff;
  midEnv += (targetMid - midEnv) * midCoeff;
  highEnv += (targetHigh - highEnv) * highCoeff;

  if (lowEnv < 0.003f) lowEnv = 0.0f;
  if (midEnv < 0.003f) midEnv = 0.0f;
  if (highEnv < 0.003f) highEnv = 0.0f;

  clearStrip(pillarL);
  clearStrip(pillarR);

  float bassLevel = clamp01((targetLow * 0.82f + lowEnv * 0.18f) * 2.05f);
  float reaction = 0.45f + 0.85f * clamp01(midiReaction);
  float master = clamp01(midiMaster) * PILLAR_MASTER_CAP;
  uint8_t baseR, baseG, baseB;
  hsvToRgb(pillarHue, pillarSat, pillarVal, baseR, baseG, baseB);

  bool blastActive = (now - fxCenterBlastStartMs) < FX_CENTER_BLAST_MS;
  float blastProgress = blastActive ? clamp01((float)(now - fxCenterBlastStartMs) / (float)FX_CENTER_BLAST_MS) : 1.0f;
  bool spotLeftActive = (now - fxSpotLeftStartMs) < FX_SPOT_HOLD_MS;
  bool spotRightActive = (now - fxSpotRightStartMs) < FX_SPOT_HOLD_MS;
  bool spotBothActive = (now - fxSpotBothStartMs) < FX_SPOT_HOLD_MS;
  float maxRadius = (PILLAR_ACTIVE_LED_COUNT * 0.5f) + 2.0f;

  for (int h = 0; h < PILLAR_ACTIVE_LED_COUNT; h++) {
    int idx = pillarPhysicalIndexFromHeight(h);
    if (idx < 0) continue;

    float y = (float)h / (float)(PILLAR_ACTIVE_LED_COUNT - 1);   // 0=abajo, 1=arriba
    float midWeight = 1.0f - fabsf(y - 0.5f) * 2.0f;             // pico en el centro
    if (midWeight < 0.0f) midWeight = 0.0f;
    float highWeight = y;                                         // altos dominan arriba

    float baseIntensity = clamp01(
      (bassLevel * 0.78f) +
      (midEnv * 0.68f * midWeight * reaction) +
      (highEnv * 0.85f * highWeight * reaction)
    ) * master;

    float fxBoost = 0.0f;
    if (blastActive) {
      float radius = blastProgress * maxRadius;
      float distCenter = fabsf((float)idx - (float)PILLAR_CENTER_LED);
      float ringBand = 1.9f;
      float ring = 1.0f - fabsf(distCenter - radius) / ringBand;
      if (ring > 0.0f) {
        fxBoost = fmaxf(fxBoost, ring * (1.0f - blastProgress));
      }
    }

    // En modo vertical: spot_left = extremo inferior, spot_right = extremo superior.
    if (spotLeftActive || spotBothActive) {
      float dBottom = (float)(idx - PILLAR_BOTTOM_LED);
      float bottom = 1.0f - dBottom / 7.0f;
      if (bottom > 0.0f) fxBoost = fmaxf(fxBoost, bottom * 0.95f);
    }
    if (spotRightActive || spotBothActive) {
      float dTop = (float)(PILLAR_TOP_LED - idx);
      float top = 1.0f - dTop / 7.0f;
      if (top > 0.0f) fxBoost = fmaxf(fxBoost, top * 0.95f);
    }

    float finalIntensity = clamp01(baseIntensity + fxBoost * master);

    uint8_t rr = (uint8_t)constrain((int)(baseR * finalIntensity), 0, 255);
    uint8_t gg = (uint8_t)constrain((int)(baseG * finalIntensity), 0, 255);
    uint8_t bb2 = (uint8_t)constrain((int)(baseB * finalIntensity), 0, 255);

    pillarL.setPixelColor(idx, pillarL.Color(rr, gg, bb2));
    pillarR.setPixelColor(idx, pillarR.Color(rr, gg, bb2));
  }
}

void spawnPlantPulse(PlantPulse *pulses, float signalNorm) {
  int slot = -1;
  for (int i = 0; i < MAX_PLANT_PULSES; i++) {
    if (!pulses[i].active) { slot = i; break; }
  }
  if (slot < 0) slot = 0;  // reemplaza el primero si todos ocupados
  pulses[slot].position   = 0.0f;
  pulses[slot].brightness = 0.20f + signalNorm * 0.80f;
  pulses[slot].speed      = 0.12f + signalNorm * 0.38f;
  pulses[slot].tailLen    = 0.02f + signalNorm * 0.10f;
  pulses[slot].active     = true;
}

void updatePlantPulses(PlantPulse *pulses, float dt) {
  for (int i = 0; i < MAX_PLANT_PULSES; i++) {
    if (!pulses[i].active) continue;
    pulses[i].position += pulses[i].speed * dt;
    if (pulses[i].position - pulses[i].tailLen > 1.0f) {
      pulses[i].active = false;
    }
  }
}

void applyPlantPulses(Adafruit_NeoPixel &strip, const SegmentConfig &seg, PlantPulse *pulses) {
  int count = segmentLedCount(seg);
  if (count <= 0) return;
  for (int i = 0; i < MAX_PLANT_PULSES; i++) {
    if (!pulses[i].active) continue;
    float head = pulses[i].position;
    float tail = head - pulses[i].tailLen;
    float bri  = pulses[i].brightness;
    for (int p = 0; p < count; p++) {
      float pos = (float)p / (float)(count - 1);
      if (pos > head || pos < tail) continue;
      float span = head - tail;
      float t = (span < 0.001f) ? 1.0f : (pos - tail) / span;  // 0=cola, 1=cabeza
      float intensity = bri * t;
      if (intensity <= 0.0f) continue;
      int idx = segmentPhysicalIndex(seg, p);
      uint32_t existing = strip.getPixelColor(idx);
      uint8_t er = (existing >> 16) & 0xFF;
      uint8_t eg = (existing >> 8) & 0xFF;
      uint8_t eb = existing & 0xFF;
      strip.setPixelColor(idx, strip.Color(
        (uint8_t)constrain((int)(PLANT_PULSE_R * intensity) + er, 0, 255),
        (uint8_t)constrain((int)(PLANT_PULSE_G * intensity) + eg, 0, 255),
        (uint8_t)constrain((int)(PLANT_PULSE_B * intensity) + eb, 0, 255)
      ));
    }
  }
}

void applyCursorLed(Adafruit_NeoPixel &strip, int ledIdx, unsigned long triggerMs, unsigned long now) {
  unsigned long total = CURSOR_FADE_IN_MS + CURSOR_HOLD_MS + CURSOR_FADE_OUT_MS;
  if (triggerMs == 0 || (now - triggerMs) > total) return;
  unsigned long elapsed = now - triggerMs;
  float brightness;
  if (elapsed < CURSOR_FADE_IN_MS) {
    brightness = (float)elapsed / (float)CURSOR_FADE_IN_MS;
  } else if (elapsed < (unsigned long)(CURSOR_FADE_IN_MS + CURSOR_HOLD_MS)) {
    brightness = 1.0f;
  } else {
    brightness = 1.0f - (float)(elapsed - CURSOR_FADE_IN_MS - CURSOR_HOLD_MS) / (float)CURSOR_FADE_OUT_MS;
  }
  if (brightness < 0.0f) brightness = 0.0f;
  ledIdx = clampLedIndex(strip, ledIdx);
  uint8_t b = (uint8_t)(brightness * 255.0f);
  strip.setPixelColor(ledIdx, strip.Color(b, b, b));
}

void messageReceived(String &topic, String &payload) {
  payload.trim();

  if (topic == T_CALIBRATE) {
    touchRecalibrateRequested = true;
    Serial.println("[TOUCH] Recalibración solicitada via MQTT");
    return;
  }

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
  } else if (topic == T_PILLAR_HUE) {
    pillarHue = clamp01(payload.toFloat());
  } else if (topic == T_PILLAR_SAT) {
    pillarSat = clamp01(payload.toFloat());
  } else if (topic == T_PILLAR_VAL) {
    pillarVal = clamp01(payload.toFloat());
  } else if (topic == T_FX_CENTER_BLAST) {
    if (payload.toInt() > 0) fxCenterBlastStartMs = millis();
  } else if (topic == T_FX_SPOT_LEFT) {
    if (payload.toInt() > 0) fxSpotLeftStartMs = millis();
  } else if (topic == T_FX_SPOT_RIGHT) {
    if (payload.toInt() > 0) fxSpotRightStartMs = millis();
  } else if (topic == T_FX_SPOT_BOTH) {
    if (payload.toInt() > 0) fxSpotBothStartMs = millis();
  } else if (topic == T_MIDI_MASTER) {
    midiMaster = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_SPEED) {
    midiSpeed = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_REACTION) {
    midiReaction = clamp01(payload.toFloat());
  } else if (topic == T_MIDI_COLORMIX) {
    midiColorMix = clamp01(payload.toFloat());
  } else if (topic == T_SEG_ENABLE) {
    segmentedLayoutEnabled = payload.toInt() > 0;
  } else if (topic == T_SEG_LEFT_ENABLE) {
    segLeft.enabled = payload.toInt() > 0;
  } else if (topic == T_SEG_LEFT_START) {
    segLeft.start = payload.toInt();
    sanitizeSegment(pillarL, segLeft);
    cursorLeftStartMs = millis();
  } else if (topic == T_SEG_LEFT_END) {
    segLeft.end = payload.toInt();
    sanitizeSegment(pillarL, segLeft);
    cursorLeftEndMs = millis();
  } else if (topic == T_SEG_LEFT_DIR) {
    segLeft.dir = (payload.toInt() >= 0) ? 1 : -1;
  } else if (topic == T_SEG_RIGHT_ENABLE) {
    segRight.enabled = payload.toInt() > 0;
  } else if (topic == T_SEG_RIGHT_START) {
    segRight.start = payload.toInt();
    sanitizeSegment(ring, segRight);
    cursorRightStartMs = millis();
  } else if (topic == T_SEG_RIGHT_END) {
    segRight.end = payload.toInt();
    sanitizeSegment(ring, segRight);
    cursorRightEndMs = millis();
  } else if (topic == T_SEG_RIGHT_DIR) {
    segRight.dir = (payload.toInt() >= 0) ? 1 : -1;
  } else if (topic == T_SEG_LEFT_MODIFIER) {
    segLeftModifier = payload.toInt();
  } else if (topic == T_SEG_RIGHT_MODIFIER) {
    segRightModifier = payload.toInt();
  }

  lastBrainMsgMillis = millis();
}

void subscribeBrainTopics() {
  if (!client.connected()) return;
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
  // Topics de config remota — siempre via cloud para poder actualizar
  // el broker local incluso cuando su IP cambia.
  client.subscribe(T_CFG_MODE);
  client.subscribe(T_CFG_LOCAL_HOST);
  client.subscribe(T_CFG_LOCAL_PORT);
  client.subscribe(T_CFG_APPLY);
  Serial.println("[MQTT] Suscrito a brain-led + config remota");
}

void subscribeAudioTopics() {
  if (!localEnabled || !clientLocal.connected()) return;
  clientLocal.subscribe(T_AUDIO_RMS);
  clientLocal.subscribe(T_AUDIO_LOW);
  clientLocal.subscribe(T_AUDIO_MID);
  clientLocal.subscribe(T_AUDIO_HIGH);
  clientLocal.subscribe(T_AUDIO_ONSET);
  clientLocal.subscribe(T_PILLAR_HUE);
  clientLocal.subscribe(T_PILLAR_SAT);
  clientLocal.subscribe(T_PILLAR_VAL);
  clientLocal.subscribe(T_FX_CENTER_BLAST);
  clientLocal.subscribe(T_FX_SPOT_LEFT);
  clientLocal.subscribe(T_FX_SPOT_RIGHT);
  clientLocal.subscribe(T_FX_SPOT_BOTH);
  clientLocal.subscribe(T_MIDI_MASTER);
  clientLocal.subscribe(T_MIDI_SPEED);
  clientLocal.subscribe(T_MIDI_REACTION);
  clientLocal.subscribe(T_MIDI_COLORMIX);
  clientLocal.subscribe(T_SEG_ENABLE);
  clientLocal.subscribe(T_SEG_LEFT_ENABLE);
  clientLocal.subscribe(T_SEG_LEFT_START);
  clientLocal.subscribe(T_SEG_LEFT_END);
  clientLocal.subscribe(T_SEG_LEFT_DIR);
  clientLocal.subscribe(T_SEG_RIGHT_ENABLE);
  clientLocal.subscribe(T_SEG_RIGHT_START);
  clientLocal.subscribe(T_SEG_RIGHT_END);
  clientLocal.subscribe(T_SEG_RIGHT_DIR);
  clientLocal.subscribe(T_SEG_LEFT_MODIFIER);
  clientLocal.subscribe(T_SEG_RIGHT_MODIFIER);
  clientLocal.subscribe(T_CALIBRATE);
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
  Serial.printf("[NET] IP del ESP32: %s  Gateway: %s\n",
    WiFi.localIP().toString().c_str(),
    WiFi.gatewayIP().toString().c_str());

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
  pillarL.setBrightness(55);
  pillarL.show();

  pillarR.begin();
  pillarR.setBrightness(55);
  pillarR.show();

  randomSeed(esp_random());
  for (int i = 0; i < MAX_PLANT_PULSES; i++) {
    plantPulsesL[i].active = false;
    plantPulsesR[i].active = false;
  }

  WiFi.begin(ssid, pass);
  client.begin("biomechanics-home.cloud.shiftr.io", net);
  client.onMessage(messageReceived);
  clientLocal.begin(mqtt_local_host, mqtt_local_port, netLocal);
  clientLocal.setKeepAlive(30);
  clientLocal.onMessage(messageReceived);
  connect();
}

void loop() {
  client.loop();
  clientLocal.loop();
  applyPendingMqttConfig();
  ensureCloudConnection();
  if (localEnabled && !clientLocal.connected()) {
    unsigned long now0 = millis();
    if (now0 - lastLocalConnectAttemptMs >= 5000) {
      lastLocalConnectAttemptMs = now0;
      if (clientLocal.connect(mqtt_local_id)) {
        subscribeAudioTopics();
        subscribeConfigTopics();
        publishConfigStatus();
        Serial.println("[MQTT-LOCAL] Reconectado");
      } else {
        Serial.println("[MQTT-LOCAL] fallo, próximo intento en 5s");
      }
    }
  }

  unsigned long now = millis();

  // ── 1. LECTURA CAPACITIVA ───────────────────────────────────────────────────
  if (touchRecalibrateRequested) {
    touchBaselineReady = false;
    lastTouchedState = false;
    touchRecalibrateRequested = false;
  }

  int rawTouch = touchRead(touchPin);
  if (!touchBaselineReady) {
    touchEMA = (float)rawTouch;
    touchBaselineReady = true;
    Serial.printf("[TOUCH] Baseline recalibrado: ema=%.1f\n", touchEMA);
  }

  float touchPressThreshold   = touchEMA * TOUCH_PRESS_RATIO;
  float touchReleaseThreshold = touchEMA * TOUCH_RELEASE_RATIO;
  bool isTouched = lastTouchedState
                 ? (rawTouch > touchReleaseThreshold)
                 : (rawTouch < touchPressThreshold);

  // Timeout de seguridad: si lleva más de 8s en TOCADO y el raw no está
  // claramente en rango de toque (<65%), forzar LIBRE y recalibrar.
  if (isTouched) {
    if (!lastTouchedState) touchStartMs = millis();
    else if ((millis() - touchStartMs) > TOUCH_MAX_HELD_MS && plantSignalRatio > 0.65f) {
      isTouched = false;
      touchBaselineReady = false;
      Serial.println("[TOUCH] Timeout — forzando LIBRE y recalibrando");
    }
  }

  float emaAlpha = isTouched ? EMA_ALPHA_TOUCHED : EMA_ALPHA_IDLE;
  touchEMA = emaAlpha * rawTouch + (1.0f - emaAlpha) * touchEMA;
  plantSignalRatio = (touchEMA > 0.0f) ? ((float)rawTouch / touchEMA) : 1.0f;

  if (isTouched != lastTouchedState) {
    lastTouchedState = isTouched;
    clientLocal.publish(T_ESTADO, isTouched ? "TOCADO" : "LIBRE");
    Serial.printf("[TOUCH] → %s  (raw=%d  ema=%.1f  on=%.1f  off=%.1f)\n",
            isTouched ? "TOCADO" : "LIBRE",
            rawTouch,
            touchEMA,
            touchPressThreshold,
            touchReleaseThreshold);
  }

  // ── 2. ANIMACIÓN DE LUCES (No bloqueante) ───────────────────────────────────
  if (now - lastLedMillis > INTERVAL_LEDS) {
    lastLedMillis = now;

    if (segmentedLayoutEnabled) {
      renderDualStripsSegmented(isTouched);

      // ── Modificador planta: pulsos dirigidos por señal capacitiva ──────────
      float dt = INTERVAL_LEDS / 1000.0f;
      float signalNorm = clamp01((0.90f - plantSignalRatio) / 0.60f); // invertido: ratio bajo = señal fuerte
      float spawnProb  = (1.5f + signalNorm * 8.0f) * dt; // 1.5/s ambiente, hasta 9.5/s al tocar
      bool  doSpawn    = ((float)(random(10000)) / 10000.0f) < spawnProb;

      if (segLeftModifier & 1) {
        updatePlantPulses(plantPulsesL, dt);
        if (doSpawn) spawnPlantPulse(plantPulsesL, signalNorm);
        applyPlantPulses(pillarL, segLeft, plantPulsesL);
      }
      if (segRightModifier & 1) {
        updatePlantPulses(plantPulsesR, dt);
        if (doSpawn) spawnPlantPulse(plantPulsesR, signalNorm);
        applyPlantPulses(ring, segRight, plantPulsesR);
      }

      unsigned long nowCursor = millis();
      applyCursorLed(pillarL, segLeft.start,  cursorLeftStartMs,  nowCursor);
      applyCursorLed(pillarL, segLeft.end,    cursorLeftEndMs,    nowCursor);
      applyCursorLed(ring,    segRight.start, cursorRightStartMs, nowCursor);
      applyCursorLed(ring,    segRight.end,   cursorRightEndMs,   nowCursor);
    } else {
      if (baselineActive) {
        renderRingBaseline();
      } else {
        renderRingBrain(isTouched);
      }
      renderPillarsAudio();
    }

    ring.show();
    pillarL.show();
    if (!segmentedLayoutEnabled) pillarR.show();  // en modo segmentado pillarR siempre está vacía
    clientLocal.loop();  // catch-up MQTT tras el bloqueo de show()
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

