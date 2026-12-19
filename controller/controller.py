import random
import time
import json
import os
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")
INTERVAL = float(os.getenv("INTERVAL", "1"))

TOPIC_JOYSTICK = "gateway/controller/joystick"
TOPIC_BUTTONS = "gateway/controller/buttons"

# Healthcheck: na elke verzonden meting wordt dit bestand aangeraakt.
# Docker controleert of het recent genoeg is (zie Dockerfile).
HEARTBEAT = "/tmp/heartbeat"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Bonus (beveiliging): inloggen op de broker
if MQTT_USER:
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

# Verbinden met de broker; bij een fout opnieuw proberen in plaats van te crashen
while True:
    try:
        client.connect(BROKER, PORT)
        break
    except Exception as e:
        print("broker niet bereikbaar, opnieuw over 5 s:", e)
        time.sleep(5)

client.loop_start()  # netwerkverkeer op de achtergrond afhandelen

x = 0
y = 0

while True:
    # Joystick: kleine stapjes, begrensd tussen -100 en 100
    x = max(-100, min(100, int(x * 0.9) + random.randint(-10, 10)))
    y = max(-100, min(100, int(y * 0.9) + random.randint(-10, 10)))

    joystick = {"device": "ctrl01", "x": x, "y": y, "ts": time.time()}
    buttons = {
        "device": "ctrl01",
        "a": random.randint(0, 1),
        "b": random.randint(0, 1),
        "ts": time.time(),
    }

    r1 = client.publish(TOPIC_JOYSTICK, json.dumps(joystick))
    r2 = client.publish(TOPIC_BUTTONS, json.dumps(buttons))
    print("verzonden:", joystick, buttons)

    # Heartbeat enkel bijwerken als we echt verbonden zijn met de broker
    if client.is_connected() and r1.rc == 0 and r2.rc == 0:
        with open(HEARTBEAT, "w") as f:
            f.write(str(time.time()))

    time.sleep(INTERVAL)
