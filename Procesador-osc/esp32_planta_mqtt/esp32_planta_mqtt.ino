/*
  ESP32 + 3x HW-390 → Shiftr.io MQTT
  Humedad: se publica cada 5s por planta (loop continuo, sin deep sleep —
  a este ritmo el reconectar WiFi/MQTT en cada ciclo sería más lento que
  el propio intervalo).
  Nombre: se publica una sola vez al arrancar y de nuevo cada día a las 9am
  (vía NTP), en un topic aparte — no hace falta reenviarlo junto al valor.

  Topics:
    planta/humedad   planta2/humedad   planta3/humedad   (int 0-100)
    planta/nombre    planta2/nombre    planta3/nombre    (string, poco frecuente)

  WIRING (HW-390 capacitivo, 3 cables c/u):
    Amarillo (AO) → GPIO34 (planta1) / GPIO35 (planta2) / GPIO32 (planta3)
    Rojo     (VCC)→ ESP32 3V3
    Negro    (GND)→ ESP32 GND (los 3 GND se pueden compartir en un solo cable)
  (34/35/32 son pines ADC1 — funcionan bien con WiFi activo, a diferencia de ADC2)

  CALIBRACIÓN (obligatorio por sensor — varía por sensor y tierra):
    1. Sensor en el AIRE  → Serial Monitor → anota ADC → ADC_DRY
    2. Sensor en agua     → Serial Monitor → anota ADC → ADC_WET
    HW-390 capacitivo: seco/aire = ADC alto (~2800-3200), mojado = ADC bajo (~1200-1500)
    Abajo se usa la misma calibración para las 3 — ajustá cada una por separado
    si los sensores no son idénticos.
*/

#include <WiFi.h>
#include <PubSubClient.h>
#include <time.h>

// ── Configurar aquí ─────────────────────────────────────
const char* WIFI_SSID     = "Depto";   // ⚠️ confirmar: nombre EXACTO de la red 2.4GHz
const char* WIFI_PASS     = "Dperalta92";

const char* MQTT_SERVER   = "biomechanics-home.cloud.shiftr.io";
const int   MQTT_PORT     = 1883;
const char* MQTT_USER     = "biomechanics-home";
const char* MQTT_PASS     = "du8bKKeWl3mLh3pZ";
const char* MQTT_CLIENT   = "esp32-planta-01";

const int   ADC_DRY          = 3322;   // medido en aire
const int   ADC_WET          = 1113;   // medido en agua
const long  HUMEDAD_PERIOD_MS = 5000;  // cada cuánto se publica humedad
const int   NOMBRE_HORA      = 9;      // hora del día (24h) en que se re-envía el nombre
const long  GMT_OFFSET_SEC   = -4 * 3600;  // Chile continental ≈ UTC-4 — ajustar si corresponde
const int   DST_OFFSET_SEC   = 0;

struct Planta { int pin; const char* topicHumedad; const char* topicNombre; const char* nombre; };
Planta PLANTAS[] = {
  { 34, "planta/humedad",  "planta/nombre",  "Singonio"      },
  { 35, "planta2/humedad", "planta2/nombre", "Longifolio"    },
  { 32, "planta3/humedad", "planta3/nombre", "Cactus Zigzag" },
};
const int NUM_PLANTAS = sizeof(PLANTAS) / sizeof(PLANTAS[0]);
// ────────────────────────────────────────────────────────

WiFiClient   wifiClient;
PubSubClient mqtt(wifiClient);

unsigned long lastHumedadMs = 0;
int lastNombreDiaEnviado = -1;  // día del año (yday) del último envío de nombres

int leerHumedad(int pin) {
  long sum = 0;
  for (int i = 0; i < 10; i++) { sum += analogRead(pin); delay(5); }
  int raw = sum / 10;
  int humidity = map(raw, ADC_DRY, ADC_WET, 0, 100);
  // ponytail: constrain fuera del map para cubrir edge-cases de calibración
  return constrain(humidity, 0, 100);
}

void publicarNombres() {
  for (int i = 0; i < NUM_PLANTAS; i++) {
    mqtt.publish(PLANTAS[i].topicNombre, PLANTAS[i].nombre, /*retained=*/true);
    Serial.printf("Nombre -> %s: %s\n", PLANTAS[i].topicNombre, PLANTAS[i].nombre);
  }
}

void publicarHumedades() {
  for (int i = 0; i < NUM_PLANTAS; i++) {
    int humidity = leerHumedad(PLANTAS[i].pin);
    char payload[8];
    snprintf(payload, sizeof(payload), "%d", humidity);
    mqtt.publish(PLANTAS[i].topicHumedad, payload, /*retained=*/true);
    Serial.printf("%s -> %s (%s%%)\n", PLANTAS[i].nombre, PLANTAS[i].topicHumedad, payload);
  }
}

void asegurarConexion() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.disconnect();
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    int tries = 0;
    while (WiFi.status() != WL_CONNECTED && tries < 30) { delay(500); tries++; }
  }
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected()) {
    mqtt.connect(MQTT_CLIENT, MQTT_USER, MQTT_PASS);
  }
}

void setup() {
  Serial.begin(115200);
  delay(200);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("WiFi...");
  int tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < 30) {
    delay(500); Serial.print("."); tries++;
  }

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("\nWiFi FAIL");
    return;
  }
  Serial.println("\nWiFi OK");

  configTime(GMT_OFFSET_SEC, DST_OFFSET_SEC, "pool.ntp.org");

  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  if (mqtt.connect(MQTT_CLIENT, MQTT_USER, MQTT_PASS)) {
    publicarNombres();  // una vez al boot, para que shiftr/TD tengan el nombre ya
    struct tm t;
    if (getLocalTime(&t, 2000)) lastNombreDiaEnviado = t.tm_yday;
  } else {
    Serial.printf("MQTT FAIL state=%d\n", mqtt.state());
  }
}

void loop() {
  asegurarConexion();
  mqtt.loop();

  unsigned long now = millis();
  if (now - lastHumedadMs >= HUMEDAD_PERIOD_MS) {
    lastHumedadMs = now;
    if (mqtt.connected()) publicarHumedades();
  }

  struct tm t;
  if (getLocalTime(&t, 10) && t.tm_hour == NOMBRE_HORA && t.tm_yday != lastNombreDiaEnviado) {
    if (mqtt.connected()) {
      publicarNombres();
      lastNombreDiaEnviado = t.tm_yday;
    }
  }
}
