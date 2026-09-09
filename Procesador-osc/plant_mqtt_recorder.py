#!/usr/bin/env python3
"""Graba mensajes MQTT de las plantas a CSV, para reproducirlos despues (flujo de estudio)."""
import csv
import time
from datetime import datetime

import paho.mqtt.client as mqtt

MQTT_BROKER = "biomechanics-home.cloud.shiftr.io"
MQTT_PORT = 1883
MQTT_USER = "biomechanics-home"
MQTT_PASS = "du8bKKeWl3mLh3pZ"
# Ajustar si TD escucha el broker local en vez del cloud (topics /casa/taller/#)
TOPICS = ["planta/#", "planta2/#", "planta3/#"]


def main():
    out_path = f"plantas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    f = open(out_path, "w", newline="")
    writer = csv.writer(f)
    writer.writerow(["timestamp", "time_sec", "topic", "payload"])
    f.flush()
    t0 = time.time()

    def on_connect(client, userdata, flags, rc):
        for t in TOPICS:
            client.subscribe(t)
        print(f"Conectado, grabando en {out_path} — Ctrl+C para detener")

    def on_message(client, userdata, msg):
        row = [
            datetime.now().isoformat(),
            f"{time.time() - t0:.3f}",
            msg.topic,
            msg.payload.decode(errors="replace"),
        ]
        writer.writerow(row)
        f.flush()
        print(row)

    client = mqtt.Client(client_id="plant-recorder")
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        pass
    finally:
        f.close()
        print(f"\nGuardado: {out_path}")


if __name__ == "__main__":
    main()
