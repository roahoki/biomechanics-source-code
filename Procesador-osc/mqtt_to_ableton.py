#!/usr/bin/env python3
"""
MQTT → OSC bridge: Shiftr planta/humedad → Ableton
Corre esto en background mientras trabajas en Ableton.
"""
import paho.mqtt.client as mqtt
from pythonosc.udp_client import SimpleUDPClient

MQTT_BROKER  = "biomechanics-home.cloud.shiftr.io"
MQTT_PORT    = 1883
MQTT_USER    = "biomechanics-home"
MQTT_PASS    = "du8bKKeWl3mLh3pZ"
MQTT_TOPIC   = "planta/humedad"

OSC_IP       = "127.0.0.1"
OSC_PORT     = 11001              # puerto dedicado planta (evita conflicto con ayanami en 11000)
OSC_PATH     = "/ayanami/plant1"  # float 0.0–1.0

osc = SimpleUDPClient(OSC_IP, OSC_PORT)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.subscribe(MQTT_TOPIC)
        print(f"Conectado a Shiftr → suscrito a '{MQTT_TOPIC}'")
        print(f"Reenviando como OSC {OSC_PATH} a Ableton :{OSC_PORT}")
    else:
        print(f"Error MQTT rc={rc}")

def on_message(client, userdata, msg):
    try:
        val = float(msg.payload.decode().strip())
        normalized = max(0.0, min(1.0, val / 100.0))
        osc.send_message(OSC_PATH, normalized)
        print(f"planta/humedad: {val:.0f}%  →  OSC {normalized:.2f}")
    except Exception as e:
        print(f"Error: {e}")

c = mqtt.Client(client_id="ableton-plant-bridge")
c.username_pw_set(MQTT_USER, MQTT_PASS)
c.on_connect = on_connect
c.on_message = on_message
c.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

print("Bridge corriendo — Ctrl+C para detener")
c.loop_forever()
