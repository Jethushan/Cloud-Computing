#!/bin/sh
# Startscript voor Node-RED.
# Geheimen staan niet in Git. Ze komen binnen als omgevingsvariabelen en worden
# hier als credentials voor de config-nodes in flows.json geschreven:
#  - InfluxDB-config-node: INFLUX_TOKEN
#  - MQTT-broker-config-node: MQTT_USER en MQTT_PASSWORD
USERDIR=/usr/src/node-red/userdir
INFLUX_NODE_ID=c57bfb2bddcd47f4   # id van de InfluxDB-config-node in flows.json
MQTT_NODE_ID=c19fcefe7f275189     # id van de MQTT-broker-config-node in flows.json

printf '{"%s":{"token":"%s"},"%s":{"user":"%s","password":"%s"}}\n' \
  "$INFLUX_NODE_ID" "$INFLUX_TOKEN" \
  "$MQTT_NODE_ID" "$MQTT_USER" "$MQTT_PASSWORD" > "$USERDIR/flows_cred.json"

cd /usr/src/node-red
exec node $NODE_OPTIONS node_modules/node-red/red.js --userDir "$USERDIR" flows.json
