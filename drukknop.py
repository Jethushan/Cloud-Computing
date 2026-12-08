import random, paho.mqtt.client as mqtt, time

BROKER = "localhost"
POORT = "1883"
TOPIC = "knop/status"

client = mqtt.Client(mqtt)

