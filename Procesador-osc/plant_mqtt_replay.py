#!/usr/bin/env python3
"""Reproduce un CSV grabado con plant_mqtt_recorder.py, republicando a MQTT
con el timing original. TD/Ableton lo reciben igual que si fuera en vivo."""
import csv
import sys
import time

MQTT_BROKER = "biomechanics-home.cloud.shiftr.io"
MQTT_PORT = 1883
MQTT_USER = "biomechanics-home"
MQTT_PASS = "du8bKKeWl3mLh3pZ"


def load_rows(csv_path):
    with open(csv_path, newline="") as f:
        return list(csv.DictReader(f))


def replay(csv_path, speed=1.0):
    import paho.mqtt.client as mqtt

    rows = load_rows(csv_path)
    if not rows:
        print("CSV vacio")
        return

    client = mqtt.Client(client_id="plant-replay")
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()

    last_t = 0.0
    for row in rows:
        t = float(row["time_sec"])
        wait = (t - last_t) / speed
        if wait > 0:
            time.sleep(wait)
        last_t = t
        client.publish(row["topic"], row["payload"])
        print(f"{t:.1f}s  {row['topic']} = {row['payload']}")

    client.loop_stop()
    print("Reproduccion completa")


def _selftest():
    import io
    import tempfile

    csv_text = "timestamp,time_sec,topic,payload\n2026-01-01T00:00:00,0.0,planta/humedad,42\n2026-01-01T00:00:01,1.0,planta2/humedad,55\n"
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as tmp:
        tmp.write(csv_text)
        path = tmp.name
    rows = load_rows(path)
    assert len(rows) == 2
    assert rows[0]["topic"] == "planta/humedad" and rows[0]["payload"] == "42"
    assert rows[1]["time_sec"] == "1.0"
    print("selftest OK")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        _selftest()
        sys.exit(0)
    if len(sys.argv) < 2:
        print("Uso: python plant_mqtt_replay.py archivo.csv [velocidad]")
        sys.exit(1)
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    replay(sys.argv[1], speed)
