#!/bin/sh
# Startscript voor Node-RED.
# Het InfluxDB-token staat niet in Git. Het komt binnen als omgevingsvariabele
# (INFLUX_TOKEN) en wordt hier als credential voor de InfluxDB-config-node geschreven.
USERDIR=/usr/src/node-red/userdir
INFLUX_NODE_ID=c57bfb2bddcd47f4   # id van de InfluxDB-config-node in flows.json

printf '{"%s":{"token":"%s"}}\n' "$INFLUX_NODE_ID" "$INFLUX_TOKEN" > "$USERDIR/flows_cred.json"

cd /usr/src/node-red
exec node $NODE_OPTIONS node_modules/node-red/red.js --userDir "$USERDIR" flows.json
