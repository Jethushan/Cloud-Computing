# Smart Sensor Gateway

Cloud computing opdracht – VIVES Elektronica-ICT

# Architectuur

* Controller (Python): Simuleert joystick en button data
* MQTT Broker (Mosquitto): Ontvangt en distribueert sensordata
* Node-RED: Valideert en verwerkt data met custom function nodes
* InfluxDB:  *
* Portainer: *

# Services
__________

* MQTT: intern netwerk (port 1883)
* Node-RED: 
* InfluxDB: 
* Portainer: 


# Node-RED Dataverwerking
_________________________

Twee MQTT topics worden uitgelezen:
* joystick: 
* buttons: 

Function nodes valideren:
* JSON formaat controle
* Waardebereik validatie (joystick: -1 tot 1, buttons: 0/1)
* Filtering van ongeldige data
Enkel geldige metingen worden naar InfluxDB geschreven.

# InfluxDB Dashboard
____________________
*


# CI/CD
_______
*

# Docker Compose
________________
*

# Monitoring 
____________
*

# Ontwikkeld
____________
Deze volledige containergebaseerde edge-infrastructuur werd ontwikkeld door Roeddy Bodja Mbengi, Jethushan Jeyaranjan en Jarne Boodts voor het opleidingsonderdeel Cloud Computing.

Jethushan Jeyaranjan
* Repo opzetten / Readme

Roeddy Bodja Mbengi
* Repo opzetten / Readme
* InfluxDB dashboard

Jarne Boots
* Repo opzetten / Readme

