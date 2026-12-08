import random 
import time
import json
import os
import paho.mqtt.client as mqtt
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
INTERVAL = float(os.getenv("INTERVAL", "1"))

TOPIC_JOYSTICK = "gateway/controller/joystick"
TOPIC_BUTTONS = "gateway/controller/buttons"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(BROKER, PORT)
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

    client.publish(TOPIC_JOYSTICK, json.dumps(joystick))
    client.publish(TOPIC_BUTTONS, json.dumps(buttons))
    print("verzonden:", joystick, buttons)

    time.sleep(INTERVAL)